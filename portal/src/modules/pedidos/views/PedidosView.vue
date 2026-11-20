<script setup>
import { ref, onMounted } from 'vue'

import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import { useUsuario } from '@/stores/useUsuario'
import GenerarPedidoModal from '../components/GenerarPedidoModal.vue'

import { obtenerPedidos } from '../services/pedidoService'
import FiltrosPedidos from '../components/FiltrosPedidos.vue'

import DetallePedidoModal from '../components/DetallePedidoModal.vue'
import { obtenerPedidoPorId } from '../services/pedidoService'

import { useAvisosStore } from '@/stores/avisos'

const avisos = useAvisosStore()


const filtrosActivos = ref({})

const pedidoDetalle = ref(null)
const cargandoDetalle = ref(false)


const falloCargaPedidos = ref(false)

const mostrarModalPedido = ref(false) // rep los filtros que el user ya aplicó.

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


function aplicarFiltros(filtros) {
  filtrosActivos.value = { ...filtros } // Recibe el objeto que envía FiltrosPedidos.vue mediante el emit.

  cargarPedidos(1)
}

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
 * Abre el formulario de generación.
 *
 */
function abrirGenerarPedido() {
  mostrarModalPedido.value = true
}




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
 * Se ejecuta cuando Flask confirma la creación del pedido.
 */
async function pedidoCreado() {
  mostrarModalPedido.value = false
  mostrarPedidos.value = true

  avisos.avisar('Pedido creado correctamente.', 'exito')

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
        @cerrar="mostrarModalPedido = false"
        @creado="pedidoCreado"
      />

    <DetallePedidoModal
      v-if="pedidoDetalle"
      :pedido="pedidoDetalle"
      @cerrar="pedidoDetalle = null"
    />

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