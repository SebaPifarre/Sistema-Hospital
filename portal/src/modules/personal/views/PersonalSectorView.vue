<!-- Pantalla ppal. 
 
Obtener el sectorId mediante useUsuario().
Solicitar el personal mediante personalService.js.
Guardar los resultados en una variable reactiva.
Mostrar el listado.
Manejar los estados de carga y error.
-->

<script setup>
/**
 * Pantalla inicial de gestión del personal fijo del Jefe de Servicio.
 * Muestra únicamente personal activo de su sector.
 */

import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useUsuario } from '@/stores/useUsuario'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import { obtenerPersonalActivoDelSector, obtenerTiposDeMenu, obtenerPersonaPorId, editarPersona, 
         obtenerTiposDePersonal, crearPersona, eliminarPersona } from '../services/personalService'


const { sectorId, sector } = useUsuario()

// Vars reactivas.
const personal = ref([])
const menus = ref([])
const cargando = ref(false)
const error = ref('')
const busqueda = ref('')

const personaSeleccionada = ref(null) // Datos de la persona que queremos ver.
const cargandoDetalle = ref(false)
const errorDetalle = ref('')

const personaEditando = ref(null)
const cargandoEdicion = ref(false)
const guardandoEdicion = ref(false)
const errorEdicion = ref('')
const formularioEdicion = ref({
  nombre: '',
  apellido: '',
  dni: '',
  menu_id: ''
})

const tiposPersonal = ref([])
const personaNueva = ref(false)
const cargandoCreacion = ref(false)
const guardandoCreacion = ref(false)
const errorCreacion = ref('')
const formularioCreacion = ref({
  nombre: '',
  apellido: '',
  dni: '',
  menu_id: ''
})

const personaEliminando = ref(null)
const eliminandoPersona = ref(false)
const errorEliminacion = ref('')



const menusPorId = computed(() =>
  new Map(menus.value.map((menu) => [Number(menu.id), menu.nombre])),
)

/** Devuelve el nombre del menú asignado a una persona. */
function nombreMenu(persona) {
  return menusPorId.value.get(Number(persona.menu_id)) ?? 'Menú no especificado'
}

/*
 * Identificador de la última petición.
 * Para ignorar respuestas de búsquedas anteriores.
 */
let numeroSolicitud = 0

/** Consulta el personal según el término ingresado. */
async function cargarPersonal(termino = '') {
  const solicitud = ++numeroSolicitud

  cargando.value = true
  error.value = ''

  try {
    if (sectorId.value === null || sectorId.value === undefined) {
      throw new Error('No se pudo obtener el sector del Jefe de Servicio autenticado.')
    }

    const personas = await obtenerPersonalActivoDelSector(
      sectorId.value,
      termino,
    )

    // Solo actualizamos los resultados si esta sigue siendo la última petición.
    if (solicitud === numeroSolicitud) {
      personal.value = personas
    }
  } catch (err) {
    if (solicitud === numeroSolicitud) {
      error.value = err?.detalle ?? err?.message ?? 'No se pudo cargar el personal del sector.'
    }
  } finally {
    if (solicitud === numeroSolicitud) {
      cargando.value = false
    }
  }
}

/**
 * Obtiene y muestra los datos de una persona seleccionada.
 * Mientras consulta los datos, limpia la selección y el error anterior y activa
 * el indicador de carga. Si la consulta falla, guarda un mensaje de error.
 *
 * @param {number|string} personaId ID de la persona que se quiere consultar.
 * @returns {Promise<void>} Promesa que se resuelve cuando finaliza la consulta.
 */
async function verPersona(personaId) {
    personaSeleccionada.value = null
    errorDetalle.value = ''
    cargandoDetalle.value = true

    try {
        personaSeleccionada.value = await obtenerPersonaPorId(personaId)
    } catch (err) {
        errorDetalle.value =
            err?.response?.data?.detalle ??
            err?.message ??
            'No se pudieron obtener los datos de la persona.'
    } finally {
        cargandoDetalle.value = false
    }
}


async function iniciarEdicion(personaId) {
  personaEditando.value = null
  errorEdicion.value = ''
  cargandoEdicion.value = true

  try {
    const persona = await obtenerPersonaPorId(personaId)

    personaEditando.value = persona

    // Guardamos los datos en formularioEdicion
    formularioEdicion.value = {
      nombre: persona.nombre ?? '',
      apellido: persona.apellido ?? '',
      dni: String(persona.dni ?? ''),
      menu_id: persona.menu_id ?? ''
    }
  } catch (err) {
    errorEdicion.value =
      err?.response?.data?.detalle ??
      err?.response?.data?.message ??
      err?.message ??
      'No se pudieron cargar los datos de la persona.'
  } finally {
    cargandoEdicion.value = false
  }
}


async function guardarEdicion() {
  if (!personaEditando.value) return

  guardandoEdicion.value = true
  errorEdicion.value = ''

  try {
    const datos = {
      nombre: formularioEdicion.value.nombre.trim(),
      apellido: formularioEdicion.value.apellido.trim(),
      dni: formularioEdicion.value.dni.trim(),

      // El tipo de personal y el sector se conservan.
      id_tipo_personal: personaEditando.value.tipo.id,
      sector_id: personaEditando.value.sector.id,

      menu_id: Number(formularioEdicion.value.menu_id)
    }

    await editarPersona(personaEditando.value.id, datos)

    // Cerramos el formulario.
    personaEditando.value = null

    // Actualizamos el listado conservando la búsqueda.
    await cargarPersonal(busqueda.value.trim())

  } catch (err) {
    errorEdicion.value =
      err?.response?.data?.detalle ??
      err?.response?.data?.message ??
      err?.message ??
      'No se pudieron guardar los cambios.'
  } finally {
    guardandoEdicion.value = false
  }
}

function cerrarEdicion() {
  personaEditando.value = null
  errorEdicion.value = ''
  cargandoEdicion.value = false
}


async function cargarTiposPersonal() {
  try {
    tiposPersonal.value = await obtenerTiposDePersonal()
  } catch (err) {
    error.value = 'No se pudieron cargar los tipos de personal.'
  }
}



/**
 * Inicializa el formulario para registrar una nueva persona.
 *
 * Abre el modal de creación, limpia los errores anteriores
 * y restablece los campos del formulario a sus valores iniciales.
 */
function iniciarCreacion() {
  personaNueva.value = true
  errorCreacion.value = ''

  formularioCreacion.value = {
    nombre: '',
    apellido: '',
    dni: '',
    menu_id: ''
  }
}


/**
 * Registra una nueva persona de tipo Personal Fijo.
 *
 * Obtiene los datos ingresados en el formulario, identifica el tipo
 * de personal correspondiente y envía la información al backend.
 *
 * Si la operación es exitosa, cierra el modal y actualiza
 * el listado de personal del sector.
 *
 * Si ocurre un error, muestra un mensaje y mantiene abierto
 * el formulario para permitir su corrección.
 */
async function guardarCreacion() {
  guardandoCreacion.value = true
  errorCreacion.value = ''

  try {
    // Identifico el tipo de Personal Fijo.
    const tipoFijo = tiposPersonal.value.find(
      tipo => tipo.nombre.toLowerCase() === 'personal fijo'
    )

    if (!tipoFijo) { // Pq el find() me puede devolver un undefined.
      throw new Error('No se encontró el tipo de Personal Fijo.')
    }

    // Armo el objeto que espera el backend.
    const datos = {
      nombre: formularioCreacion.value.nombre.trim(),
      apellido: formularioCreacion.value.apellido.trim(),
      dni: formularioCreacion.value.dni.trim(),
      id_tipo_personal: tipoFijo.id,
      menu_id: Number(formularioCreacion.value.menu_id)
    }

    // Creo la persona en el backend.
    await crearPersona(datos)

    // Cierro el modal.
    personaNueva.value = false

    // Actualizo el listado de personal -> para q se pueda ver al toque la personita nueva que agreamos.
    await cargarPersonal(busqueda.value.trim())

  } catch (err) {
    errorCreacion.value =
      err?.detalle ?? err?.message ?? 'No se pudo crear la persona.'
  } finally {
    guardandoCreacion.value = false
  }
}

/**
 * Cierra el modal de creación de personal fijo.
 *
 * Oculta el formulario y limpia los errores anteriores
 * sin realizar modificaciones en la base de datos.
 */
function cerrarCreacion() {
  personaNueva.value = false
  errorCreacion.value = ''
}



/**
 * Prepara la eliminación de una persona.
 *
 * Guarda la persona seleccionada y limpia los errores anteriores
 * para mostrar el modal de confirmación.
 *
 * @param {Object} persona - Persona que se desea eliminar.
 */
function iniciarEliminacion(persona) {
  personaEliminando.value = persona
  errorEliminacion.value = ''
}


/**
 * Confirma la eliminación de la persona seleccionada.
 *
 * Solicita la eliminación al backend y, si es exitosa,
 * cierra el modal y actualiza el listado de personal activo.
 *
 * Si ocurre un error, lo muestra y mantiene abierto el modal.
 */
async function confirmarEliminacion() {
  if (!personaEliminando.value || eliminandoPersona.value) return

  eliminandoPersona.value = true
  errorEliminacion.value = ''

  try {
    // Solicito la eliminación al backend.
    await eliminarPersona(personaEliminando.value.id)

    // Ya eliminé
    personaEliminando.value = null

  } catch (err) {
    errorEliminacion.value =
      err?.detalle ?? err?.message ?? 'No se pudo eliminar la persona.'

    return
  } finally {
    eliminandoPersona.value = false
  }

  // Actualizo el listado.
  await cargarPersonal(busqueda.value.trim())
}

/**
 * Cierra el modal de confirmación de eliminación.
 *
 * Descarta la persona seleccionada y limpia los errores
 * sin realizar ninguna operación en el backend.
 */
function cerrarEliminacion() {
  if (eliminandoPersona.value) return // Para q no se cierre el modal mientras el back está procesando la eliminación.

  personaEliminando.value = null
  errorEliminacion.value = ''
}



/** Consulta el personal y el catálogo de menús al entrar a la pantalla. */
async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    if (sectorId.value === null || sectorId.value === undefined) {
      throw new Error('No se pudo obtener el sector del Jefe de Servicio autenticado.')
    }

    menus.value = await obtenerTiposDeMenu()
    tiposPersonal.value = await obtenerTiposDePersonal()

    await cargarPersonal()

  } catch (err) {
    error.value = err?.detalle ?? err?.message ?? 'No se pudo cargar el personal del sector.'
  }
}

/*
 * DEBOUNCE:
 * Esperamos 400 ms desde el último cambio en el buscador
 * antes de consultar nuevamente al backend.
 */
let temporizador = null

watch(busqueda, (nuevoValor) => {
  console.log('Cambió la búsqueda:', nuevoValor)

  clearTimeout(temporizador)

  temporizador = setTimeout(() => {
    console.log('Ejecutando búsqueda:', nuevoValor)
    cargarPersonal(nuevoValor.trim())
  }, 400)
})

/** Al salir de la pantalla, cancelamos el temporizador pendiente. */
onBeforeUnmount(() => {
  clearTimeout(temporizador)
})


onMounted(cargarDatos)
</script>

<template>
    <section class="pantalla-personal">
        <EncabezadoPagina 
            icono="personal" 
            titulo="Personal del sector"
            :bajada="sector ? `Personal fijo activo de ${sector}` : 'Personal fijo activo de tu sector'"
        />

      <button
        type="button"
        class="boton boton-agregar"
        @click="iniciarCreacion"
      >
        Agregar personal fijo
      </button>

    <!-- BUSCADOR -->
    <div class="buscador-personal">
      <label for="buscar-personal">Buscar personal</label>

      <div class="campo-busqueda">
        <input
          id="buscar-personal"
          v-model="busqueda"
          type="search"
          placeholder="Nombre, apellido o DNI..."
          autocomplete="off"
        />

        <button
          v-if="busqueda"
          type="button"
          class="boton-limpiar"
          aria-label="Limpiar búsqueda"
          @click="busqueda = ''"
        >
          Limpiar
        </button>
      </div>
    </div>
    
    <!-- CARGANDO -->
    <div v-if="cargando" class="tarjeta estado-listado" role="status" aria-live="polite">
      <span class="indicador-carga" aria-hidden="true"></span>
      <p>Cargando personal del sector…</p>
    </div>

    <!-- ERROR -->
    <div v-else-if="error" class="tarjeta estado-listado" role="alert">
      <p class="aviso aviso-error">{{ error }}</p>
      <button class="boton boton-secundario" type="button" @click="cargarDatos">
        Reintentar
      </button>
    </div>

    <!-- SIN RESULTADOS -->
    <div v-else-if="personal.length === 0" class="tarjeta estado-listado">
      <p class="vacio-titulo">
        {{ busqueda.trim()
          ? 'No se encontraron personas.'
          : 'Todavía no hay personal activo en este sector.'
        }}
      </p>

      <p class="texto-suave">
        {{ busqueda.trim()
          ? 'Probá con otro nombre, apellido o DNI.'
          : 'Cuando haya personas registradas, aparecerán en este listado.'
        }}
      </p>
    </div>

    <!-- LISTADO -->
    <div v-else class="listado-personal" aria-label="Personal fijo activo">
      <article v-for="persona in personal" :key="persona.id" class="tarjeta fila-personal">

        <!-- Info personal -->
         <div class="informacion-personal">

            <div class="avatar-personal" aria-hidden="true">
              {{ persona.nombre?.charAt(0) }}{{ persona.apellido?.charAt(0) }}
            </div>
            <div class="datos-personal">
              <h2>{{ persona.nombre }} {{ persona.apellido }}</h2>
              <p>{{ nombreMenu(persona) }}</p>
          </div>
        </div>

        <!-- Botones junto a persona -->
         <div class="acciones-personal">

            <button
                type="button"
                class="boton boton-secundario"
                @click="verPersona(persona.id)"
            >
                Ver
            </button>
            <button
                type="button"
                class="boton boton-secundario"
                @click="iniciarEdicion(persona.id)"
            >
                Editar
            </button>
            <button
              type="button"
              class="boton boton-eliminar"
              @click="iniciarEliminacion(persona)"
            >
              Eliminar
            </button>
         </div>

      
      </article>
    </div>

    <p v-if="!cargando && !error && personal.length" class="total-personal">
      {{ personal.length }} {{ personal.length === 1 ? 'persona activa' : 'personas activas' }}
    </p>

    <!-- MODAL VER PERSONA -->
    <div
        v-if="cargandoDetalle || errorDetalle || personaSeleccionada"
        class="fondo-modal"
        @click.self="personaSeleccionada = null; errorDetalle = ''"
    >
        <div
            class="modal-personal tarjeta"
            role="dialog"
            aria-modal="true"
            aria-labelledby="titulo-modal"
        >
            <h2 id="titulo-modal">Información del personal</h2>

            <p v-if="cargandoDetalle">Cargando información...</p>

            <p v-else-if="errorDetalle" class="aviso aviso-error">
                {{ errorDetalle }}
            </p>

            <div v-else-if="personaSeleccionada" class="detalle-personal">
                <p>
                    <strong>Nombre:</strong>
                    {{ personaSeleccionada.nombre }}
                </p>

                <p>
                    <strong>Apellido:</strong>
                    {{ personaSeleccionada.apellido }}
                </p>

                <p>
                    <strong>DNI:</strong>
                    {{ personaSeleccionada.dni }}
                </p>

                <p>
                    <strong>Tipo de menú:</strong>
                    {{ nombreMenu(personaSeleccionada) }}
                </p>

                <p>
                    <strong>Estado:</strong>
                    {{ personaSeleccionada.estado }}
                </p>

                <p>
                    <strong>Sector:</strong>
                    {{ personaSeleccionada.sector?.nombre ?? 'Sin sector' }}
                </p>
            </div>

            <button
                type="button"
                class="boton boton-secundario"
                @click="personaSeleccionada = null; errorDetalle = ''"
            >
                Cerrar
            </button>
        </div>
    </div>


    <!-- MODAL EDITAR PERSONA -->
    <div
      v-if="cargandoEdicion || personaEditando || errorEdicion"
      class="fondo-modal"
      @click.self="!guardandoEdicion && (personaEditando = null)"
    >
      <div
        class="modal-personal tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-edicion"
      >
        <h2 id="titulo-edicion">Editar personal</h2>

        <p v-if="cargandoEdicion">
          Cargando información...
        </p>

        <div v-else-if="errorEdicion" class="estado-error-modal">
          <p class="aviso aviso-error" role="alert">
            {{ errorEdicion }}
          </p>

          <button
            type="button"
            class="boton boton-secundario"
            @click="cerrarEdicion"
          >
            Cerrar
          </button>
        </div>

        <form
          v-else-if="personaEditando"
          class="formulario-personal"
          @submit.prevent="guardarEdicion"
        >
          <div class="campo-formulario">
            <label for="nombre">Nombre</label>
            <input
              id="nombre"
              v-model="formularioEdicion.nombre"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="apellido">Apellido</label>
            <input
              id="apellido"
              v-model="formularioEdicion.apellido"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="dni">DNI</label>
            <input
              id="dni"
              v-model="formularioEdicion.dni"
              type="text"
              inputmode="numeric"
              pattern="[0-9]{7,8}"
              maxlength="8"
              minlength="7"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="menu">Tipo de menú</label>
            <select
              id="menu"
              v-model="formularioEdicion.menu_id"
              required
            >
              <option value="" disabled>
                Seleccioná un menú
              </option>

              <option
                v-for="menu in menus"
                :key="menu.id"
                :value="menu.id"
              >
                {{ menu.nombre }}
              </option>
            </select>
          </div>

          <div class="acciones-formulario">
            <button
              type="button"
              class="boton boton-secundario"
              :disabled="guardandoEdicion"
              @click="personaEditando = null"
            >
              Cancelar
            </button>

            <button
              type="submit"
              class="boton"
              :disabled="guardandoEdicion"
            >
              {{ guardandoEdicion ? 'Guardando...' : 'Guardar cambios' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- MODAL AGREGAR PERSONAL FIJO -->
    <div
      v-if="personaNueva"
      class="fondo-modal"
      @click.self="!guardandoCreacion && cerrarCreacion()"
    >
      <div
        class="modal-personal tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-creacion"
      >
        <h2 id="titulo-creacion">Agregar personal fijo</h2>

        <form
          class="formulario-personal"
          @submit.prevent="guardarCreacion"
        >
          <!-- NOMBRE -->
          <div class="campo-formulario">
            <label for="nuevo-nombre">Nombre</label>
            <input
              id="nuevo-nombre"
              v-model="formularioCreacion.nombre"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <!-- APELLIDO -->
          <div class="campo-formulario">
            <label for="nuevo-apellido">Apellido</label>
            <input
              id="nuevo-apellido"
              v-model="formularioCreacion.apellido"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <!-- DNI -->
          <div class="campo-formulario">
            <label for="nuevo-dni">DNI</label>
            <input
              id="nuevo-dni"
              v-model="formularioCreacion.dni"
              type="text"
              inputmode="numeric"
              pattern="[0-9]{7,8}"
              maxlength="8"
              minlength="7"
              required
            />
          </div>

          <!-- TIPO DE MENÚ -->
          <div class="campo-formulario">
            <label for="nuevo-menu">Tipo de menú</label>
            <select
              id="nuevo-menu"
              v-model="formularioCreacion.menu_id"
              required
            >
              <option value="" disabled>
                Seleccioná un menú
              </option>

              <option
                v-for="menu in menus"
                :key="menu.id"
                :value="menu.id"
              >
                {{ menu.nombre }}
              </option>
            </select>
          </div>

          <!-- MENSAJE DE ERROR -->
          <p
            v-if="errorCreacion"
            class="aviso aviso-error"
            role="alert"
          >
            {{ errorCreacion }}
          </p>

          <!-- BOTONES -->
          <div class="acciones-formulario">
            <button
              type="button"
              class="boton boton-secundario"
              :disabled="guardandoCreacion"
              @click="cerrarCreacion"
            >
              Cancelar
            </button>

            <button
              type="submit"
              class="boton"
              :disabled="guardandoCreacion"
            >
              {{ guardandoCreacion ? 'Guardando...' : 'Agregar personal' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- MODAL ELIMINAR PERSONAL FIJO -->
    <div
      v-if="personaEliminando"
      class="fondo-modal"
      @click.self="cerrarEliminacion"
    >
      <div
        class="modal-personal tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-eliminacion"
      >
        <h2 id="titulo-eliminacion">
          Eliminar personal fijo
        </h2>

        <p>
          ¿Estás seguro de que querés eliminar a
          <strong>
            {{ personaEliminando.nombre }}
            {{ personaEliminando.apellido }}
          </strong>?
        </p>

        <p>
          Esta persona dejará de aparecer en el listado de personal activo.
        </p>

        <!-- MENSAJE DE ERROR -->
        <p
          v-if="errorEliminacion"
          class="aviso aviso-error"
          role="alert"
        >
          {{ errorEliminacion }}
        </p>

        <!-- BOTONES -->
        <div class="acciones-formulario">
          <button
            type="button"
            class="boton boton-secundario"
            :disabled="eliminandoPersona"
            @click="cerrarEliminacion"
          >
            Cancelar
          </button>

          <button
            type="button"
            class="boton boton-eliminar"
            :disabled="eliminandoPersona"
            @click="confirmarEliminacion"
          >
            {{ eliminandoPersona ? 'Eliminando...' : 'Sí, eliminar' }}
          </button>
        </div>
      </div>
    </div>


  </section>
</template>


<style scoped>

.pantalla-personal {
  width: min(100%, 1050px);
  margin: 0 auto;
}

.buscador-personal {
  margin-bottom: 20px;
}

.buscador-personal label {
  display: block;
  margin-bottom: 8px;
  font-weight: 650;
}

.campo-busqueda {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border: 1px solid var(--borde);
  border-radius: 12px;
  background: white;
}

.campo-busqueda input {
  flex: 1;
  min-width: 0;
  padding: 8px;
  border: none;
  outline: none;
  background: transparent;
  font: inherit;
}

.boton-limpiar {
  padding: 6px 10px;
  border: none;
  border-radius: 8px;
  background: var(--revisar-fondo);
  color: var(--marino);
  cursor: pointer;
  font: inherit;
}

.listado-personal {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr));
  gap: 12px;
}

.fila-personal {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  min-width: 0;
  padding: 16px 18px;
}

.informacion-personal { /* Mantiene el avatar y los datos juntos*/
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.acciones-personal {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  flex-shrink: 0;
}



.avatar-personal {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  color: var(--marino);
  background: var(--revisar-fondo);
  font-weight: 750;
  text-transform: uppercase;
}

.datos-personal {
  min-width: 0;
}

.datos-personal h2 {
  overflow-wrap: normal; /* Ahora el naveador va a tratar de mantener las palabras completas (sin partirlas en cualquier carácter)*/
  word-break: normal;
  font-size: 1rem;
  margin: 0;
}

.datos-personal p,
.texto-suave {
  margin: 4px 0 0;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

.estado-listado {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 12px;
  padding: 22px;
}

.estado-listado > p {
  margin: 0;
}

.vacio-titulo {
  font-weight: 650;
}

.total-personal {
  margin: 14px 2px 0;
  color: var(--texto-suave);
  font-size: 0.88rem;
}

.indicador-carga {
  width: 26px;
  height: 26px;
  border: 3px solid var(--borde);
  border-top-color: var(--datos);
  border-radius: 50%;
  animation: girar 0.8s linear infinite;
}

.fondo-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  padding: 20px;
  background: rgba(13, 42, 71, 0.55);
}

.modal-personal {
  width: min(100%, 480px);
  padding: 26px;
}

.modal-personal h2 {
  margin-bottom: 20px;
}

.detalle-personal {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.detalle-personal p {
  margin: 0;
}

.formulario-personal {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.campo-formulario {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.campo-formulario label {
  font-weight: 650;
}

.campo-formulario input,
.campo-formulario select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid var(--borde);
  border-radius: 8px;
  font: inherit;
}

.acciones-formulario {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 10px;
}

/* Botón para agregar personal fijo */
.boton-agregar {
  background-color: rgba(3, 201, 169);
  color: white;
  border: none;
  transition: background-color 0.2s ease;
  padding: 6px 10px;
  margin: 16px;
  margin-bottom: 25px;
  margin-left: 0;

}

.boton-agregar:hover {
  background-color: rgba(27, 163, 156);
}

.boton-agregar:active {
  background-color: rgba(27, 163, 156);
}


/* Botones de eliminación */
.boton-eliminar {
  background-color: #dc3545;
  color: white;
  border: none;
  transition: background-color 0.2s ease;
}

.boton-eliminar:hover:not(:disabled) {
  background-color: #b02a37;
}

.boton-eliminar:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 767px) {
  .listado-personal {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
