<script setup>
import { ref, computed, watch, nextTick, onMounted, onUnmounted } from 'vue'

import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import { useUsuario } from '@/stores/useUsuario'
import GenerarPedidoModal from '../components/GenerarPedidoModal.vue'

import FiltrosPedidos from '../components/FiltrosPedidos.vue'

import DetallePedidoModal from '../components/DetallePedidoModal.vue'

import { useAvisosStore } from '@/stores/avisos'

import {
  obtenerPedidos,
  obtenerPedidoPorId,
  abrirPermisoPedido,
  eliminarPedido,
  cancelarPermisoPedido
} from '../services/pedidoService'

import { useAuthStore } from '@/stores/auth'


const avisos = useAvisosStore()


const filtrosActivos = ref({})

const pedidoDetalle = ref(null)
const cargandoDetalle = ref(false)

// Error de horario de corte al intentar modificar o eliminar.
const errorCorteDetalle = ref('')


const falloCargaPedidos = ref(false)

const mostrarModalPedido = ref(false) // rep los filtros que el user ya aplicó.

// Permiso y datos del formulario de creación/modificación.
const permisoFormulario = ref(null)
const pedidoEditar = ref(null)
const errorEditarExistente = ref('')

// Permiso y datos de la eliminación.
const permisoEliminar = ref(null)
const pedidoEliminar = ref(null)
const eliminando = ref(false)

// Reloj para controlar el período de gracia de eliminación.
const relojEliminar = ref(Date.now())

/** Devuelve la fecha de corte del permiso de eliminación en milisegundos, o null si no hay permiso. */
const corteEliminar = computed(() =>
  permisoEliminar.value
    ? new Date(permisoEliminar.value.fecha_corte).getTime()
    : null
)

/** Devuelve el vencimiento del permiso de eliminación en milisegundos, o null si no hay permiso. */
const venceEliminar = computed(() =>
  permisoEliminar.value
    ? new Date(permisoEliminar.value.fecha_vencimiento).getTime()
    : null
)

/** Indica si pasó la fecha de corte y el permiso de eliminación sigue dentro del período de gracia. */
const graciaEliminar = computed(() =>
  corteEliminar.value != null &&
  relojEliminar.value > corteEliminar.value &&
  relojEliminar.value <= venceEliminar.value
)

/** Indica si el reloj ya pasó el vencimiento del permiso de eliminación. */
const vencioEliminar = computed(() =>
  venceEliminar.value != null &&
  relojEliminar.value > venceEliminar.value
)

/** Formatea el tiempo restante del período de gracia en MM:SS. */
const restanteEliminar = computed(() => {
  if (!graciaEliminar.value) return ''

  const segundos = Math.max(
    0,
    Math.ceil((venceEliminar.value - relojEliminar.value) / 1000)
  )

  const minutos = String(Math.floor(segundos / 60)).padStart(2, '0')
  const resto = String(segundos % 60).padStart(2, '0')

  return `${minutos}:${resto}`
})

let temporizadorEliminar = null



// Datos del usuario autenticado.
const { sector } = useUsuario()

// Estado de la pantalla.
const mostrarPedidos = ref(false)
const cargandoPedidos = ref(false)
const error = ref('')

// Pedidos obtenidos desde Flask.
const pedidos = ref([])

// Paginación.
const paginaActual = ref(1)
const totalPaginas = ref(1)

/**
 * Consulta los pedidos del sector autenticado.
 */
async function cargarPedidos(pagina = 1) {
  cargandoPedidos.value = true
  falloCargaPedidos.value = false

  try {
    const respuesta = await obtenerPedidos(
      pagina,
      filtrosActivos.value
    )

    pedidos.value = respuesta.pedidos ?? []
    paginaActual.value = respuesta.current_page ?? pagina
    totalPaginas.value = respuesta.pages ?? 0

  } catch (err) {
    // El cliente HTTP ya mostró el error.
    // No mostramos otro aviso desde esta vista.
    falloCargaPedidos.value = true

  } finally {
    cargandoPedidos.value = false
  }
}


/**
 * Guarda los filtros elegidos y vuelve a consultar desde la primera página.
 *
 * @param {Object} filtros Criterios seleccionados por el usuario.
 */
function aplicarFiltros(filtros) {
  filtrosActivos.value = { ...filtros } // Recibe el objeto que envía FiltrosPedidos.vue mediante el emit.

  cargarPedidos(1)
}

/** Borra los filtros activos y vuelve a consultar la primera página. */
function limpiarFiltros() {
  filtrosActivos.value = {}

  cargarPedidos(1)
}

/**
 * Muestra u oculta el listado de pedidos.
 */
function alternarPedidos() {
  mostrarPedidos.value = !mostrarPedidos.value

  if (mostrarPedidos.value) {
    cargarPedidos()
  }
}


/**
 * Da formato legible a una fecha.
 */
function formatearFecha(fecha) {
  if (!fecha) return '—'

  const fechaConvertida = new Date(fecha)

  if (Number.isNaN(fechaConvertida.getTime())) {
    return '—'
  }

  return fechaConvertida.toLocaleDateString('es-AR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: 'UTC'
  })
}


/**
 * Normaliza el estado del pedido, usando su identificador cuando falta el nombre.
 *
 * @param {Object} pedido Pedido cuyo estado se quiere mostrar.
 * @returns {string} Nombre del estado en minúsculas o desconocido.
 */
function obtenerEstado(pedido) {
  if (pedido.estado) {
    return pedido.estado.toLowerCase()
  }

  const estados = {
    1: 'confirmado',
    2: 'autorizado',
    3: 'rechazado'
  }

  return estados[pedido.id_estado] ?? 'desconocido'
}


/**
 * Solicita un permiso temporal y abre el formulario
 * para generar pedidos.
 */
async function abrirGenerarPedido() {
  errorEditarExistente.value = ''
  try {
    permisoFormulario.value = await abrirPermisoPedido('crear')

    pedidoEditar.value = null
    mostrarModalPedido.value = true

  } catch {
    // El cliente HTTP centralizado ya informó el error.
  }
}



/**
 * Solicita autorización para modificar un pedido.
 * Si el horario de corte venció, conserva abierto el detalle
 * y guarda el mensaje para mostrarlo dentro del modal.
 *
 * @param {Object} pedido - Pedido que se desea modificar.
 */
async function abrirModificarPedido(pedido) {
  errorCorteDetalle.value = ''

  try {
    const permiso = await abrirPermisoPedido(
      'modificar',
      pedido.id
    )

    permisoFormulario.value = permiso
    pedidoEditar.value = pedido

    pedidoDetalle.value = null
    mostrarModalPedido.value = true

  } catch (error) {
    if (
      error.status === 409 &&
      /horario de corte|período de gracia|plazo.*venc|fecha.*cerrad/i.test(error.detalle)
    ) {
      errorCorteDetalle.value =
        `No se puede modificar el pedido. ${error.detalle}`
    }

    // Los demás errores los maneja cliente.js.
  }
}

/**
 * Abre la edición de un pedido cuya fecha ya estaba ocupada.
 * Reutiliza el detalle, el permiso y el formulario de modificación existentes.
 */
async function editarPedidoExistente(pedidoId) {
  errorEditarExistente.value = ''

  try {
    const pedido = await obtenerPedidoPorId(pedidoId)
    const permiso = await abrirPermisoPedido('modificar', pedidoId)

    // Desmontar creación para cancelar su permiso y volver a montar el formulario
    // con los datos del pedido existente (precargarPedido se ejecuta onMounted).
    mostrarModalPedido.value = false
    await nextTick()
    pedidoEditar.value = pedido
    permisoFormulario.value = permiso
    mostrarModalPedido.value = true
  } catch (error) {
    // El interceptor ya muestra los errores generales; el corte se presenta acá.
    if (error?.status === 409 && /horario de corte|período de gracia|plazo.*venc|fecha.*cerrad/i.test(error.detalle ?? '')) {
      errorEditarExistente.value = error.detalle
    }
  }
}

/**
 * Cierra el formulario y limpia los datos de la operación.
 */
function cerrarFormulario() {
  mostrarModalPedido.value = false
  permisoFormulario.value = null
  pedidoEditar.value = null
}


/**
 * Solicita un permiso temporal para eliminar un pedido
 * y abre el diálogo de confirmación.
 *
 * @param {Object} pedido - Pedido que se desea eliminar.
 */
async function abrirEliminarPedido(pedido) {
  try {

    if (permisoEliminar.value || eliminando.value) return


    permisoEliminar.value = await abrirPermisoPedido(
      'eliminar',
      pedido.id
    )

    pedidoEliminar.value = pedido
    pedidoDetalle.value = null

    relojEliminar.value = Date.now()

    /** Actualiza el reloj que controla la vigencia del permiso de eliminación. */
    temporizadorEliminar = window.setInterval(() => {
      relojEliminar.value = Date.now()
    }, 1000)

  } catch(error) {
    if (
      error.status === 409 &&
      /horario de corte|período de gracia|plazo.*venc|fecha.*cerrad/i.test(error.detalle)
    ) {
      errorCorteDetalle.value =
        `No se puede eliminar el pedido. ${error.detalle}`
    }

    // Los demás errores los maneja cliente.js.
  }
}

/**
 * Cierra la confirmación de eliminación y cancela
 * el permiso si no fue consumido.
 *
 * @param {boolean} consumido - Indica si Flask confirmó la eliminación.
 */
function cerrarEliminarPedido(consumido = false) {
  if (eliminando.value) return

  if (!consumido && permisoEliminar.value?.token) {
    cancelarPermisoPedido(
      permisoEliminar.value.token
    ).catch(() => {})
  }

  clearInterval(temporizadorEliminar)
  temporizadorEliminar = null

  permisoEliminar.value = null
  pedidoEliminar.value = null
}


/**
 * Confirma la eliminación lógica del pedido
 * utilizando el permiso temporal vigente.
 */
async function confirmarEliminarPedido() {
  if (
    eliminando.value ||
    vencioEliminar.value ||
    !pedidoEliminar.value
  ) {
    return
  }

  eliminando.value = true

  try {
    await eliminarPedido(
      pedidoEliminar.value.id,
      permisoEliminar.value.token
    )

    eliminando.value = false
    cerrarEliminarPedido(true)

    avisos.avisar(
      'Pedido eliminado correctamente.',
      'exito'
    )

    mostrarPedidos.value = true

    await cargarPedidos(paginaActual.value)

  } catch {
    // El interceptor centralizado ya mostró el error.

  } finally {
    eliminando.value = false
  }
}

/**
 * Consulta el pedido y muestra su detalle cuando finaliza la carga.
 *
 * @param {number|string} pedidoId ID del pedido que se quiere consultar.
 * @returns {Promise<void>} Promesa que se resuelve cuando termina la consulta.
 */
async function verDetallePedido(pedidoId) {
  if (cargandoDetalle.value) return

  cargandoDetalle.value = true
  pedidoDetalle.value = null

  try {
    pedidoDetalle.value = await obtenerPedidoPorId(pedidoId)

  } catch (err) {
    // cliente.js ya muestra el error correspondiente.
    // No abrimos el modal si la consulta falla.

  } finally {
    cargandoDetalle.value = false
  }
}


/**
 * Intenta cancelar el permiso de eliminación
 * cuando el usuario abandona o recarga la página.
 */
function cancelarEliminacionAlSalir() {
  if (eliminando.value || !permisoEliminar.value?.token) return

  const csrf = useAuthStore().csrfToken

  const base = (
    import.meta.env.VITE_API_URL || '/api'
  ).replace(/\/$/, '')

  fetch(
    `${base}/requests/operation-permits/${permisoEliminar.value.token}`,
    {
      method: 'DELETE',
      credentials: 'include',
      keepalive: true,
      headers: csrf
        ? { 'X-CSRF-TOKEN': csrf }
        : {}
    }
  ).catch(() => {})
}



/**
 * Si termina el período de gracia, cierra la confirmación
 * y cancela el permiso no utilizado.
 */
watch(vencioEliminar, (yaVencio) => {
  if (yaVencio && !eliminando.value) {
    cerrarEliminarPedido()
  }
})

/** Registra la cancelación del permiso de eliminación al abandonar o recargar la página. */
onMounted(() => {
  window.addEventListener(
    'pagehide',
    cancelarEliminacionAlSalir
  )
})

/** Retira el evento de salida, detiene el reloj y solicita cancelar el permiso de eliminación pendiente. */
onUnmounted(() => {
  window.removeEventListener(
    'pagehide',
    cancelarEliminacionAlSalir
  )

  clearInterval(temporizadorEliminar)

  if (permisoEliminar.value?.token) {
    cancelarPermisoPedido(
      permisoEliminar.value.token
    ).catch(() => {})
  }
})




/**
 * Se ejecuta cuando Flask confirma la creación
 * o modificación de un pedido.
 */
async function pedidoCreado() {
  const editado = Boolean(pedidoEditar.value)

  cerrarFormulario()

  mostrarPedidos.value = true

  avisos.avisar(
    editado
      ? 'Pedido modificado correctamente.'
      : 'Pedido creado correctamente.',
    'exito'
  )

  await cargarPedidos(1)
}


// No necesitamos cargar pedidos hasta que el user abra la sección "Ver pedidos".
</script>

<template>
  <section class="pantalla-pedidos">

    <!-- Encabezado -->
    <EncabezadoPagina
      icono="pedidos"
      titulo="Gestión de pedidos"
      :bajada="
        sector
          ? `Administración de pedidos de ${sector}`
          : 'Administración de pedidos del sector'
      "
    />

    <!-- Acciones -->
    <div class="acciones-principales">

      <button
        type="button"
        class="boton boton-primario"
        @click="abrirGenerarPedido"
      >
        + Generar pedido
      </button>

      <button
        type="button"
        class="boton boton-secundario"
        @click="alternarPedidos"
      >
        {{ mostrarPedidos ? 'Ocultar pedidos' : 'Ver pedidos' }}
      </button>

    </div>

    <!-- Listado de pedidos -->
    <section
      v-if="mostrarPedidos"
      class="tarjeta seccion-pedidos"
    >

      <div class="encabezado-listado">

        <h2>Pedidos del sector</h2>

        <button
          type="button"
          class="boton boton-secundario"
          :disabled="cargandoPedidos"
          @click="cargarPedidos(paginaActual)"
        >
          Actualizar
        </button>

      </div>


      <FiltrosPedidos
        @aplicar="aplicarFiltros"
        @limpiar="limpiarFiltros"
      />

      <!-- Cargando -->
      <div v-if="cargandoPedidos" class="estado-listado">
        <p>Cargando pedidos...</p>
      </div>

      <!-- La consulta falló -->
      <div
        v-else-if="falloCargaPedidos"
        class="estado-listado"
      >
        <p class="texto-suave">
          No se pudo actualizar el listado de pedidos.
        </p>

        <button
          type="button"
          class="boton boton-secundario"
          @click="cargarPedidos(paginaActual)"
        >
          Volver a consultar
        </button>
      </div>

      <!-- Sin pedidos -->
      <div v-else-if="pedidos.length === 0" class="estado-listado">
        <p v-if="Object.keys(filtrosActivos).length > 0">
            No se encontraron pedidos que coincidan con los filtros seleccionados.
          </p>

          <p v-else>
            Todavía no hay pedidos registrados en este sector.
          </p>      
        </div>


      <!-- Tabla -->
      <template v-else>

        <div class="contenedor-tabla">
          <table class="tabla-pedidos">
            <thead>
              <tr>
                <th>Pedido</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>

            <tbody>
              <tr
                v-for="pedido in pedidos"
                :key="pedido.id"
              >
                <!-- PEDIDO -->
                <td class="celda-pedido">
                  Pedido {{ formatearFecha(pedido.fecha_inicio) }}
                </td>

                <!-- ESTADO -->
                <td>
                  <span
                    class="estado-pedido"
                    :class="obtenerEstado(pedido)"
                  >
                    {{ obtenerEstado(pedido) }}
                  </span>
                </td>

                <!-- ACCIONES -->
                <td>
                  <button
                    type="button"
                    class="boton boton-secundario"
                    :disabled="cargandoDetalle"
                    @click="verDetallePedido(pedido.id)"
                  >
                    Ver detalle
                  </button>
                </td>
              </tr>
            </tbody>
          </table>



        </div>

        <!-- Paginación -->
        <div class="paginacion">

          <button
            type="button"
            class="boton boton-secundario"
            :disabled="paginaActual <= 1 || cargandoPedidos"
            @click="cargarPedidos(paginaActual - 1)"
          >
            Anterior
          </button>

          <span>
            Página {{ paginaActual }} de {{ totalPaginas }}
          </span>

          <button
            type="button"
            class="boton boton-secundario"
            :disabled="paginaActual >= totalPaginas || cargandoPedidos"
            @click="cargarPedidos(paginaActual + 1)"
          >
            Siguiente
          </button>

        </div>

      </template>

    </section>

    <GenerarPedidoModal
      v-if="mostrarModalPedido"
      :permiso="permisoFormulario"
      :pedido-editar="pedidoEditar"
      :error-editar-existente="errorEditarExistente"
      @editar-existente="editarPedidoExistente"
      @cerrar="cerrarFormulario"
      @creado="pedidoCreado"
      />

    <DetallePedidoModal
      v-if="pedidoDetalle"
      :pedido="pedidoDetalle"
      :error-corte="errorCorteDetalle"
      @cerrar="
        pedidoDetalle = null;
        errorCorteDetalle = ''
      "
      @modificar="abrirModificarPedido"
      @eliminar="abrirEliminarPedido"
    />

    <!-- Confirmación de eliminación lógica -->
    <div
      v-if="pedidoEliminar"
      class="fondo-confirmacion"
      role="dialog"
      aria-modal="true"
      aria-label="Eliminar pedido"
    >
      <section class="tarjeta confirmacion-eliminar">

        <h3>
          ¿Eliminar pedido #{{ pedidoEliminar.id }}?
        </h3>

        <p>
          Esta operación elimina lógicamente el pedido
          y sus solicitudes.
        </p>

        <!-- Aviso durante el período de gracia -->
        <p
          v-if="graciaEliminar"
          class="aviso-corte"
          role="alert"
        >
          El corte ya pasó. Tenés {{ restanteEliminar }}
          para confirmar la eliminación.
        </p>

        <!-- Aviso de vencimiento -->
        <p
          v-if="vencioEliminar"
          role="alert"
        >
          El período de gracia venció.
          No podés eliminar este pedido.
        </p>

        <div class="acciones-principales">

          <button
            class="boton boton-secundario"
            type="button"
            :disabled="eliminando"
            @click="cerrarEliminarPedido()"
          >
            Cancelar
          </button>

          <button
            class="boton boton-primario"
            type="button"
            :disabled="eliminando || vencioEliminar"
            @click="confirmarEliminarPedido"
          >
            {{
              eliminando
                ? 'Eliminando...'
                : 'Confirmar eliminación'
            }}
          </button>

        </div>
      </section>
    </div>

  </section>
</template>

<style scoped>
.pantalla-pedidos {
  width: min(100%, 1050px);
  margin: 0 auto;
  color: var(--texto);
}

.acciones-principales {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 24px 0;
}

.seccion-pedidos {
  padding: 24px;
}

.encabezado-listado {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
}

.encabezado-listado h2 {
  margin: 0;
}

.estado-listado {
  padding: 20px 0;
  color: var(--texto-suave);
}

.contenedor-tabla {
  width: 100%;
  overflow-x: auto;
}

.tabla-pedidos {
  width: 100%;
  border-collapse: collapse;
}

.tabla-pedidos th,
.tabla-pedidos td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid var(--borde);
}

.tabla-pedidos th {
  font-weight: 650;
  background: var(--superficie-suave);
  color: var(--texto);
}

.tabla-pedidos td { color: var(--texto); }
.tabla-pedidos tbody tr:hover { background: var(--superficie-suave); }
.paginacion { color: var(--texto-suave); }


/* Tabla de pedidos */
.tabla-pedidos {
  width: 100%;
  border-collapse: collapse;
  color: var(--texto);
}

.tabla-pedidos th,
.tabla-pedidos td {
  padding: 16px;
  border-bottom: 1px solid var(--borde);
  text-align: left;
  vertical-align: middle;
}

.tabla-pedidos thead {
  background: var(--superficie-suave);
  color: var(--texto);
}

.tabla-pedidos tbody tr:hover {
  background: var(--superficie-suave);
}

/* Fecha del pedido */
.celda-pedido {
  font-weight: 600;
  color: var(--texto);
}

/* Estados */
.estado-pedido {
  display: inline-block;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  text-transform: capitalize;
}

/* Confirmado: azul */
.estado-pedido.confirmado {
  background: var(--revisar-fondo);
  color: var(--revisar);
}

/* Autorizado: verde */
.estado-pedido.autorizado {
  background: var(--autorizado-fondo);
  color: var(--autorizado);
}

/* Rechazado: rojo */
.estado-pedido.rechazado {
  background: var(--rechazado-fondo);
  color: var(--rechazado);
}

/* Estado desconocido */
.estado-pedido.desconocido {
  background: var(--superficie-suave);
  color: var(--texto-suave);
}

/* Botón alineado a la derecha */
.tabla-pedidos th:last-child,
.tabla-pedidos td:last-child {
  text-align: right;
}


.paginacion {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
}


/* Fondo del diálogo de eliminación */
.fondo-confirmacion {
  position: fixed;
  inset: 0;
  z-index: 1200;

  display: flex;
  justify-content: center;
  align-items: center;

  background: color-mix(
    in srgb,
    var(--tinta) 55%,
    transparent
  );
}

/* Tarjeta de confirmación */
.confirmacion-eliminar {
  padding: 28px;
  width: min(95vw, 520px);
  color: var(--texto);
}


.aviso-corte {
  padding: 12px 16px;
  margin: 12px 0;

  border: 1px solid #dc2626;
  border-left: 4px solid #dc2626;
  border-radius: 8px;

  color: #991b1b;
  background-color: #fee2e2;

  font-size: 14px;
  line-height: 1.5;
}

.aviso-corte strong {
  color: #b91c1c;
  font-weight: 700;
}


@media (max-width: 600px) {
  .encabezado-listado {
    align-items: flex-start;
    flex-direction: column;
  }

  .seccion-pedidos {
    padding: 16px;
  }

  .paginacion {
    flex-wrap: wrap;
  }
}
</style>