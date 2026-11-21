<script setup>
/**
 * Pantalla inicial de gestión del personal fijo del Jefe de Servicio.
 * Muestra únicamente personal activo de su sector.
 */

import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useUsuario } from '@/stores/useUsuario'
import { useAvisosStore } from '@/stores/avisos'
import { useFormulario } from '@/composables/useFormulario'
import { requerido, dni, nombre, longitud } from '@/utils/validaciones'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import BuscarPersonal from '../componentes/BuscarPersonal.vue'
import ListarPersonal from '../componentes/ListarPersonal.vue'
import VerPersonalModal from '../componentes/VerPersonalModal.vue'
import EditarPersonalModal from '../componentes/EditarPersonalModal.vue'
import AgregarPersonalModal from '../componentes/AgregarPersonalModal.vue'
import EliminarPersonalModal from '../componentes/EliminarPersonalModal.vue'
import { obtenerPersonalActivoDelSector, obtenerTiposDeMenu, obtenerPersonaPorId, editarPersona, 
         obtenerTiposDePersonal, crearPersona, eliminarPersona } from '../services/personalService'


const { sectorId, sector } = useUsuario()
const avisos = useAvisosStore()

// Vars reactivas.
const personal = ref([])
const menus = ref([])
const cargando = ref(false)
const error = ref('') // Solo errores locales (por ejemplo, falta de sector)
const falloCargaPersonal = ref(false)
const busqueda = ref('')

const personaSeleccionada = ref(null) // Datos de la persona que queremos ver.
const cargandoDetalle = ref(false)
const errorDetalle = ref('')

const personaEditando = ref(null)
const cargandoEdicion = ref(false)
const {
  valores: formularioEdicion,
  errores: erroresEdicion,
  enviando: guardandoEdicion,
  enviar: enviarEdicion,
  cargar: cargarEdicion,
} = useFormulario(
  { nombre: '', apellido: '', dni: '', menu_id: '' },
  {
    nombre: [requerido('Ingresá el nombre.'), nombre(), longitud(1, 100)],
    apellido: [requerido('Ingresá el apellido.'), nombre(), longitud(1, 100)],
    dni: [requerido('Ingresá el DNI.'), dni()],
    menu_id: [requerido('Seleccioná un menú.')],
  },
)

const tiposPersonal = ref([])
const personaNueva = ref(false)
const {
  valores: formularioCreacion,
  errores: erroresCreacion,
  enviando: guardandoCreacion,
  enviar: enviarCreacion,
  cargar: cargarCreacion,
} = useFormulario(
  { nombre: '', apellido: '', dni: '', menu_id: '' },
  {
    nombre: [requerido('Ingresá el nombre.'), nombre(), longitud(1, 100)],
    apellido: [requerido('Ingresá el apellido.'), nombre(), longitud(1, 100)],
    dni: [requerido('Ingresá el DNI.'), dni()],
    menu_id: [requerido('Seleccioná un menú.')],
  },
)

const personaEliminando = ref(null)
const eliminandoPersona = ref(false)
const errorEliminacion = ref('')



/** Indexa los nombres de menú por ID numérico para consultar el menú de cada persona. */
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
  falloCargaPersonal.value = false
  error.value = ''

  try {
    if (sectorId.value === null || sectorId.value === undefined) {
      throw new Error('No se pudo obtener el sector del Jefe de Servicio autenticado.')
    }

    const personas = await obtenerPersonalActivoDelSector(sectorId.value, termino)

    // Ignoramos las respuestas de búsquedas anteriores.
    if (solicitud === numeroSolicitud) {
      personal.value = personas
    }
  } catch (err) {
    if (solicitud === numeroSolicitud) {
      if (typeof err?.status === 'number') {
        // El interceptor HTTP ya avisó al usuario.
        falloCargaPersonal.value = true
      } else {
        // Error local: no pasó por el interceptor.
        error.value = err?.message ?? 'No se pudo cargar el personal del sector.'
      }
    }
  } finally {
    if (solicitud === numeroSolicitud) {
      cargando.value = false
    }
  }
}

/**
 * Obtiene y muestra los datos de una persona seleccionada.
 * Mientras consulta los datos, limpia la selección y activa el indicador
 * de carga. Si falla, el interceptor HTTP muestra el aviso global.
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
    // cliente.js ya muestra los errores HTTP.
    // No abrimos el detalle si la consulta falló.
  } finally {
    cargandoDetalle.value = false
  }
}

/**
 * Consulta los datos de la persona y precarga el formulario de edición.
 *
 * @param {number|string} personaId ID de la persona que se quiere editar.
 * @returns {Promise<void>} Promesa que se resuelve cuando termina la carga.
 */
async function iniciarEdicion(personaId) {
  personaEditando.value = null
  cargarEdicion({}) // Resetea valores y errores antes de abrir otra edición.
  cargandoEdicion.value = true

  try {
    const persona = await obtenerPersonaPorId(personaId)
    personaEditando.value = persona
    cargarEdicion({
      nombre: persona.nombre ?? '',
      apellido: persona.apellido ?? '',
      dni: String(persona.dni ?? ''),
      menu_id: persona.menu_id ?? '',
    })
  } catch (err) {
    // Los errores HTTP ya se presentan mediante cliente.js.
  } finally {
    cargandoEdicion.value = false
  }
}

/** Valida y guarda la edición. Si se confirma, cierra el modal y recarga el listado con la búsqueda actual. */
async function guardarEdicion() {
  if (!personaEditando.value || guardandoEdicion.value) return

  try {
    /** Normaliza los datos validados y conserva el tipo de personal y el sector originales al guardar. */
    const enviado = await enviarEdicion(async (valores) => {
      const datos = {
        nombre: valores.nombre.trim(),
        apellido: valores.apellido.trim(),
        dni: valores.dni.trim(),
        // No se permite cambiar el sector ni el tipo de personal.
        id_tipo_personal: personaEditando.value.tipo.id,
        sector_id: personaEditando.value.sector.id,
        menu_id: Number(valores.menu_id),
      }
      await editarPersona(personaEditando.value.id, datos)
    })

    if (!enviado) return // Error de validación: modal permanece abierto.

    personaEditando.value = null
    avisos.avisar('Persona actualizada correctamente.', 'exito')
    await cargarPersonal(busqueda.value.trim())
  } catch (err) {
    // Errores HTTP generales: cliente.js ya avisó; errores 400 por campo:
    // enviarEdicion los colocó en erroresEdicion.
    if (typeof err?.status !== 'number') {
      erroresEdicion.value = {
        ...erroresEdicion.value,
        general: err?.message ?? 'No se pudieron guardar los cambios.',
      }
    }
  }
}

/** Cierra la edición, limpia el formulario y restablece su estado de carga. */
function cerrarEdicion() {
  personaEditando.value = null
  cargarEdicion({})
  cargandoEdicion.value = false
}


/** Carga el catálogo de tipos de personal y registra un error local si falla la consulta. */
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
  cargarCreacion({})
}

/** Registra una persona fija usando validación por campo y envío protegido. */
async function guardarCreacion() {
  if (guardandoCreacion.value) return

  try {
    /** Envía los datos validados con el ID del tipo Personal Fijo. */
    const enviado = await enviarCreacion(async (valores) => {
      const tipoFijo = tiposPersonal.value.find(
        (tipo) => tipo.nombre.toLowerCase() === 'personal fijo',
      )
      if (!tipoFijo) throw new Error('No se encontró el tipo de Personal Fijo.')

      const datos = {
        nombre: valores.nombre.trim(),
        apellido: valores.apellido.trim(),
        dni: valores.dni.trim(),
        id_tipo_personal: tipoFijo.id,
        menu_id: Number(valores.menu_id),
      }
      await crearPersona(datos)
    })

    if (!enviado) return

    personaNueva.value = false
    avisos.avisar('Persona creada correctamente.', 'exito')
    await cargarPersonal(busqueda.value.trim())
  } catch (err) {
    if (typeof err?.status !== 'number') {
      erroresCreacion.value = {
        ...erroresCreacion.value,
        general: err?.message ?? 'No se pudo crear la persona.',
      }
    }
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
  cargarCreacion({})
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
    await eliminarPersona(personaEliminando.value.id)

    personaEliminando.value = null
    avisos.avisar('Persona eliminada correctamente.', 'exito')
    await cargarPersonal(busqueda.value.trim())

  } catch (err) {
    // Los errores HTTP ya aparecen en AvisosFlotantes.
    // Reservamos este mensaje para errores propios del componente.
    if (typeof err?.status !== 'number') {
      errorEliminacion.value = err?.message ?? 'No se pudo eliminar la persona.'
    }
  } finally {
    eliminandoPersona.value = false
  }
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



/** Consulta el personal y los catálogos al entrar a la pantalla. */
async function cargarDatos() {
  cargando.value = true
  falloCargaPersonal.value = false
  error.value = ''

  try {
    if (sectorId.value === null || sectorId.value === undefined) {
      throw new Error('No se pudo obtener el sector del Jefe de Servicio autenticado.')
    }

    menus.value = await obtenerTiposDeMenu()
    tiposPersonal.value = await obtenerTiposDePersonal()
    await cargarPersonal(busqueda.value.trim())
  } catch (err) {
    cargando.value = false
    if (typeof err?.status === 'number') {
      // El cliente HTTP ya informó el fallo del catálogo.
      falloCargaPersonal.value = true
    } else {
      error.value = err?.message ?? 'No se pudieron cargar los datos iniciales.'
    }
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
        class="boton boton-primario boton-agregar"
        @click="iniciarCreacion"
      >
        Agregar personal fijo
      </button>

    <BuscarPersonal
      :busqueda="busqueda"
      @actualizar-busqueda="busqueda = $event"
    />

    <div v-if="cargando" class="tarjeta estado-listado" role="status" aria-live="polite">
      <span class="indicador-carga" aria-hidden="true"></span>
      <p>Cargando personal del sector…</p>
    </div>

    <!-- Consulta fallida: el interceptor ya mostró el error HTTP. -->
    <div v-else-if="error || falloCargaPersonal" class="tarjeta estado-listado">
      <p v-if="error" class="aviso aviso-error" role="alert">{{ error }}</p>
      <p v-else class="texto-suave">No se pudo actualizar el listado de personal.</p>
      <button class="boton boton-secundario" type="button" @click="cargarDatos">
        Volver a consultar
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

    <ListarPersonal
      v-else
      :personal="personal"
      :nombre-menu="nombreMenu"
      @ver="verPersona"
      @editar="iniciarEdicion"
      @eliminar="iniciarEliminacion"
    />

    <VerPersonalModal
      v-if="cargandoDetalle || personaSeleccionada"
      :persona-seleccionada="personaSeleccionada"
      :cargando-detalle="cargandoDetalle"
      :error-detalle="errorDetalle"
      :nombre-menu="nombreMenu"
      @cerrar="personaSeleccionada = null; errorDetalle = ''"
    />

    <EditarPersonalModal
      v-if="cargandoEdicion || personaEditando"
      :persona-editando="personaEditando"
      :cargando-edicion="cargandoEdicion"
      :guardando-edicion="guardandoEdicion"
      :errores="erroresEdicion"
      :formulario="formularioEdicion"
      :menus="menus"
      @guardar="guardarEdicion"
      @cerrar="cerrarEdicion"
      @cancelar="personaEditando = null"
      @cerrar-fondo="!guardandoEdicion && (personaEditando = null)"
    />

    <AgregarPersonalModal
      v-if="personaNueva"
      :formulario="formularioCreacion"
      :menus="menus"
      :guardando-creacion="guardandoCreacion"
      :errores="erroresCreacion"
      @guardar="guardarCreacion"
      @cerrar="cerrarCreacion"
    />

    <EliminarPersonalModal
      v-if="personaEliminando"
      :persona-eliminando="personaEliminando"
      :eliminando-persona="eliminandoPersona"
      :error-eliminacion="errorEliminacion"
      @cerrar="cerrarEliminacion"
      @confirmar="confirmarEliminacion"
    />


  </section>
</template>

<style scoped>
.pantalla-personal {
  width: min(100%, 1050px);
  margin: 0 auto;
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

.indicador-carga {
  width: 26px;
  height: 26px;
  border: 3px solid var(--borde);
  border-top-color: var(--datos);
  border-radius: 50%;
  animation: girar 0.8s linear infinite;
}


.boton-agregar { margin: 16px 0 25px; }

@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}
</style>