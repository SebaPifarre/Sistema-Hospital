<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'

import SelectorComidas from './SelectorComidas.vue'

import {
  buscarResidentes,
  obtenerTipoResidenteId,
  obtenerTiposDeMenu,
} from '../services/personalService'

// Datos que nos envía GenerarPedidoModal.vue.
const props = defineProps({
  personasSeleccionadas: {
    type: Object,
    required: true,
  },
})

// Eventos que enviamos al modal.
const emit = defineEmits(['actualizar-persona'])

// Datos obtenidos del backend.
const residentes = ref([])
const menus = ref([])
const tipoResidenteId = ref(null)

// Buscador.
const busqueda = ref('')

// Estado de la consulta.
const cargando = ref(false)
const error = ref('')

// Control de búsquedas.
let temporizadorBusqueda = null
let numeroSolicitud = 0
let componenteDesmontado = false

/**
 * Identifica a los residentes seleccionados.
 *
 * Utilizamos el tipo de personal para no incluir
 * en este contador al personal fijo.
 */
const cantidadResidentesSeleccionados = computed(() =>
  Object.values(props.personasSeleccionadas).filter(
    (persona) =>
      persona.tipo?.nombre?.trim().toLowerCase() === 'residente'
  ).length
)

/**
 * Devuelve el nombre del menú asignado a una persona.
 */
function nombreMenu(menuId) {
  const menu = menus.value.find(
    (menu) => menu.id === menuId
  )

  return menu?.nombre ?? 'Menú no disponible'
}


/**
 * Devuelve la clase CSS correspondiente al tipo de menú.
 */
function claseMenu(menuId) {
  const nombre = nombreMenu(menuId).trim().toLowerCase()

  if (nombre === 'vegetariano') return 'menu-vegetariano'
  if (nombre === 'general') return 'menu-general'
  if (nombre === 'celíaco' || nombre === 'celiaco') return 'menu-celiaco'

  return 'menu-desconocido'
}



/**
 * Comprueba si un residente está incluido en el pedido.
 */
function estaSeleccionado(personaId) {
  return Object.prototype.hasOwnProperty.call(
    props.personasSeleccionadas,
    personaId
  )
}

/**
 * Obtiene las comidas seleccionadas de un residente.
 */
function comidasDeResidente(personaId) {
  return props.personasSeleccionadas[personaId]?.comidas ?? []
}

/**
 * Agrega o quita un residente del pedido.
 */
function alternarResidente(residente) {
  if (estaSeleccionado(residente.id)) {
    emit('actualizar-persona', {
      persona: residente,
      comidas: null,
    })
  } else {
    emit('actualizar-persona', {
      persona: residente,
      comidas: [],
    })
  }
}

/**
 * Actualiza las comidas seleccionadas de un residente.
 */
function actualizarComidas(residente, comidas) {
  emit('actualizar-persona', {
    persona: residente,
    comidas,
  })
}

/**
 * Consulta residentes activos usando el texto del buscador.
 */
async function cargarResidentes() {
  if (tipoResidenteId.value == null) return

  // Cada búsqueda tiene un identificador.
  // Así ignoramos respuestas de búsquedas anteriores.
  const solicitudActual = ++numeroSolicitud

  cargando.value = true
  error.value = ''

  try {
    const resultado = await buscarResidentes(
      tipoResidenteId.value,
      busqueda.value
    )

    // Puede haber terminado otra búsqueda más reciente.
    if (
      solicitudActual !== numeroSolicitud ||
      componenteDesmontado
    ) {
      return
    }

    residentes.value = resultado

  } catch (err) {
    if (
      solicitudActual !== numeroSolicitud ||
      componenteDesmontado
    ) {
      return
    }

    residentes.value = []

    error.value =
      err?.detalle ??
      err?.message ??
      'No se pudieron cargar los residentes.'

  } finally {
    if (
      solicitudActual === numeroSolicitud &&
      !componenteDesmontado
    ) {
      cargando.value = false
    }
  }
}

/**
 * Inicializa los datos necesarios para el selector.
 */
async function inicializar() {
  cargando.value = true
  error.value = ''

  try {
    const [idResidente, tiposMenu] = await Promise.all([
      obtenerTipoResidenteId(),
      obtenerTiposDeMenu(),
    ])

    if (componenteDesmontado) return

    tipoResidenteId.value = idResidente
    menus.value = tiposMenu

    await cargarResidentes()

  } catch (err) {
    if (componenteDesmontado) return

    error.value =
      err?.detalle ??
      err?.message ??
      'No se pudo inicializar el buscador.'

    cargando.value = false
  }
}

/**
 * Observa lo que escribe el usuario.
 *
 * Espera 400 ms antes de consultar Flask.
 */
watch(busqueda, () => {
  clearTimeout(temporizadorBusqueda)

  // Invalidamos inmediatamente cualquier búsqueda anterior.
  numeroSolicitud++

  // Evitamos mostrar resultados viejos mientras espera.
  residentes.value = []
  cargando.value = true

  temporizadorBusqueda = setTimeout(() => {
    cargarResidentes()
  }, 400)
})

/** Inicializa los catálogos y la búsqueda de residentes al montar el selector. */
onMounted(() => {
  inicializar()
})

/** Cancela el temporizador e invalida las búsquedas pendientes al desmontar el selector. */
onUnmounted(() => {
  componenteDesmontado = true

  // Cancelamos el temporizador pendiente.
  clearTimeout(temporizadorBusqueda)

  // Invalidamos cualquier consulta que siga en curso.
  numeroSolicitud++
})
</script>

<template>
  <section class="selector-residentes">

    <!-- Encabezado -->
    <div class="encabezado-selector">
      <h4>Residentes</h4>

      <p class="texto-suave">
        Buscá residentes activos de cualquier sector
        y seleccioná las comidas que recibirán.
      </p>

      <p class="texto-suave">
        Residentes seleccionados:
        <strong>{{ cantidadResidentesSeleccionados }}</strong>
      </p>
    </div>

    <!-- Buscador -->
    <div class="campo-busqueda">

      <label for="buscar-residente">
        Buscar por nombre, apellido o DNI
      </label>

      <input
        id="buscar-residente"
        v-model="busqueda"
        type="search"
        placeholder="Ej.: García o 40123456"
        autocomplete="off"
      />

    </div>

    <!-- Estado de carga -->
    <p
      v-if="cargando"
      class="texto-suave"
      role="status"
    >
      Buscando residentes...
    </p>

    <!-- Error -->
    <div
      v-else-if="error"
      class="mensaje-error"
      role="alert"
    >
      <p>{{ error }}</p>

      <button
        type="button"
        class="boton boton-secundario"
        @click="cargarResidentes"
      >
        Reintentar
      </button>
    </div>

    <!-- Sin resultados -->
    <div
      v-else-if="residentes.length === 0"
      class="sin-resultados"
    >
      <p v-if="busqueda.trim()">
        No se encontraron residentes con esa búsqueda.
      </p>

      <p v-else>
        No se encontraron residentes activos.
      </p>
    </div>

    <!-- Resultados -->
    <div
      v-else
      class="listado-residentes"
    >

      <article
        v-for="residente in residentes"
        :key="residente.id"
        class="tarjeta-residente"
      >

        <div class="informacion-residente">

          <div class="datos-residente">

            <strong>
              {{ residente.apellido }}, {{ residente.nombre }}
            </strong>

            <p class="texto-suave">
              DNI: {{ residente.dni }}
            </p>

            <!-- Etiqueta del tipo de menú -->
            <div
                class="etiqueta-menu"
                :class="claseMenu(residente.menu_id)"
                >
                <!-- Vegetariano: hoja -->
                <svg
                    v-if="claseMenu(residente.menu_id) === 'menu-vegetariano'"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                >
                    <path d="M20 4c-9 0-15 4-15 11a5 5 0 0 0 5 5c7 0 11-6 10-16Z" />
                    <path d="M4 21c3-6 7-10 13-13" />
                </svg>

                <!-- General: tres líneas -->
                <svg
                    v-else-if="claseMenu(residente.menu_id) === 'menu-general'"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                    aria-hidden="true"
                >
                    <path d="M4 6h16" />
                    <path d="M4 12h16" />
                    <path d="M4 18h16" />
                </svg>

                <!-- Celíaco: trigo tachado -->
                <svg
                    v-else-if="claseMenu(residente.menu_id) === 'menu-celiaco'"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="1.8"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                    aria-hidden="true"
                >
                    <path d="M12 22V7" />
                    <path d="M12 10C8 10 7 7 7 5c3 0 5 2 5 5Z" />
                    <path d="M12 14c4 0 5-3 5-5-3 0-5 2-5 5Z" />
                    <path d="M12 18c-4 0-5-3-5-5 3 0 5 2 5 5Z" />
                    <path d="M12 8c3 0 4-3 4-5-3 0-4 2-4 5Z" />
                    <path d="M3 3l18 18" />
                </svg>

                <span>{{ nombreMenu(residente.menu_id) }}</span>
                </div>

            </div>

            <button
                type="button"
                class="boton"
                :class="
                estaSeleccionado(residente.id)
                    ? 'boton-quitar'
                    : 'boton-agregar'
                "
                @click="alternarResidente(residente)"
            >
                {{ estaSeleccionado(residente.id) ? 'Quitar' : 'Agregar' }}
            </button>

        </div>

        <!-- Comidas seleccionadas -->
        <SelectorComidas
          v-if="estaSeleccionado(residente.id)"
          :comidas="comidasDeResidente(residente.id)"
          @actualizar="
            (comidas) => actualizarComidas(residente, comidas)
          "
        />

      </article>

    </div>

  </section>
</template>

<style scoped>
.selector-residentes {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.encabezado-selector h4 {
  margin: 0 0 8px;
}

.texto-suave {
  margin: 4px 0;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

.campo-busqueda {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.campo-busqueda label {
  font-weight: 600;
}

.campo-busqueda input {
  width: 100%;
  padding: 12px;

  border: 1px solid var(--borde);
  border-radius: 8px;

  background: var(--fondo, white);
  color: inherit;
  font: inherit;
}

.campo-busqueda input:focus {
  outline: 2px solid #078d83;
  outline-offset: 2px;
}

.listado-residentes {
  display: flex;
  flex-direction: column;
  gap: 12px;

  max-height: 440px;
  overflow-y: auto;
}

.tarjeta-residente {
  padding: 16px;

  border: 1px solid var(--borde);
  border-radius: 10px;
}

.informacion-residente {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
}

.datos-residente {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 5px;
}

.boton-agregar {
  background: #078d83;
  color: white;
}

.boton-quitar {
  background: #fce8e8;
  color: #a52a2a;
}

.sin-resultados {
  padding: 20px;
  text-align: center;

  color: var(--texto-suave);
}

.mensaje-error {
  color: #b42318;
}


/* Estilo general de las etiquetas */
.etiqueta-menu {
  display: inline-flex;
  align-items: center;
  gap: 7px;

  width: fit-content;
  padding: 6px 12px;
  margin-top: 8px;

  border-radius: 20px;

  font-size: 0.85rem;
  font-weight: 600;
  line-height: 1.2;
}

/* Íconos */
.etiqueta-menu svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
}

/* Menú vegetariano */
.menu-vegetariano {
  background-color: #44e9b9;
  color: #064c3a;
}

/* Menú general */
.menu-general {
  background-color: #901050;
  color: #ffffff;
}

/* Menú celíaco */
.menu-celiaco {
  background-color: #edeb6e;
  color: #595500;
}

/* Menú desconocido */
.menu-desconocido {
  background-color: #e5e7eb;
  color: #374151;
}


@media (max-width: 600px) {
  .informacion-residente {
    flex-direction: column;
  }

  .informacion-residente button {
    width: 100%;
  }
}
</style>