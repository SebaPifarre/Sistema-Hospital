<script setup>
import { ref, computed, watch } from 'vue'

import SelectorComidas from './SelectorComidas.vue'

import {
  obtenerPersonalActivoDelSector,
  obtenerTiposDeMenu,
} from '@/modules/personal/services/personalService'

// Datos recibidos desde GenerarPedidoModal.vue.
const props = defineProps({
  sectorId: {
    type: Number,
    required: true,
  },

  personasSeleccionadas: {
    type: Object,
    required: true,
  },
})

// Eventos que comunicaremos al modal.
const emit = defineEmits([
  'actualizar-persona',
  'asignar-comida-todos',
])

// Datos obtenidos desde el backend.
const personal = ref([])
const menus = ref([])

// Estado de carga.
const cargando = ref(false)
const error = ref('')

// Comida elegida para la asignación masiva.
const comidaMasiva = ref('almuerzo')

const tiposComida = [
  { valor: 'desayuno', nombre: 'Desayuno' },
  { valor: 'almuerzo', nombre: 'Almuerzo' },
  { valor: 'merienda', nombre: 'Merienda' },
  { valor: 'cena', nombre: 'Cena' },
]

/**
 * Filtra el personal fijo activo.
 *
 * Aunque el endpoint ya devuelve personas activas,
 * verificamos también el tipo para excluir residentes.
 */
const personalFijo = computed(() =>
  personal.value.filter(
    (persona) =>
      persona.tipo?.nombre?.trim().toLowerCase() === 'personal fijo' &&
      persona.estado === 'activo'
  )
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
 * Devuelve una clase CSS según el tipo de menú.
 */
function claseMenu(menuId) {
  const nombre = nombreMenu(menuId).trim().toLowerCase()

  if (nombre === 'vegetariano') return 'menu-vegetariano'
  if (nombre === 'general') return 'menu-general'
  if (nombre === 'celíaco' || nombre === 'celiaco') return 'menu-celiaco'

  return 'menu-desconocido'
}

/**
 * Comprueba si una persona está incluida en el pedido.
 */
function estaSeleccionada(personaId) {
  return Object.prototype.hasOwnProperty.call(
    props.personasSeleccionadas,
    personaId
  )
}

/**
 * Obtiene las comidas seleccionadas para una persona.
 */
function comidasDePersona(personaId) {
  return props.personasSeleccionadas[personaId]?.comidas ?? []
}

/**
 * Agrega o quita una persona del pedido.
 */
function alternarPersona(persona) {
  if (estaSeleccionada(persona.id)) {
    emit('actualizar-persona', {
      persona,
      comidas: null,
    })
  } else {
    emit('actualizar-persona', {
      persona,
      comidas: [],
    })
  }
}

/**
 * Actualiza las comidas de una persona seleccionada.
 */
function actualizarComidas(persona, comidas) {
  emit('actualizar-persona', {
    persona,
    comidas,
  })
}

/**
 * Solicita asignar una comida a todas las personas
 * del listado de personal fijo.
 */
function asignarComidaATodos() {
  emit('asignar-comida-todos', {
    personas: personalFijo.value,
    comida: comidaMasiva.value,
  })
}

/**
 * Obtiene personal y menús desde Flask.
 */
async function cargarDatos() {
  if (props.sectorId == null) return

  cargando.value = true
  error.value = ''

  try {
    const [personas, tiposMenu] = await Promise.all([
      obtenerPersonalActivoDelSector(props.sectorId),
      obtenerTiposDeMenu(),
    ])

    personal.value = personas
    menus.value = tiposMenu

  } catch (err) {
    error.value =
      err?.detalle ??
      err?.message ??
      'No se pudo cargar el personal.'

  } finally {
    cargando.value = false
  }
}

// Cargamos los datos al recibir el sector y
// también si el sector cambia.
watch(
  () => props.sectorId,
  () => cargarDatos(),
  { immediate: true }
)
</script>

<template>
  <div class="selector-personal">

    <!-- Encabezado -->
    <div class="encabezado-selector">
      <div>
        <h4>Personal fijo del sector</h4>

        <p class="texto-suave">
          Seleccioná las personas y las comidas que recibirán.
        </p>
      </div>
    </div>

    <!-- Cargando -->
    <p v-if="cargando" class="texto-suave">
      Cargando personal...
    </p>

    <!-- Error -->
    <div v-else-if="error" class="mensaje-error">
      <p>{{ error }}</p>

      <button
        type="button"
        class="boton boton-secundario"
        @click="cargarDatos"
      >
        Reintentar
      </button>
    </div>

    <!-- Sin personal fijo -->
    <p
      v-else-if="personalFijo.length === 0"
      class="texto-suave"
    >
      No hay personal fijo activo registrado en este sector.
    </p>

    <template v-else>

      <!-- Asignación masiva -->
      <div class="asignacion-masiva">

        <label for="comida-masiva">
          Asignar una comida a todo el personal
        </label>

        <div class="acciones-masivas">

          <select
            id="comida-masiva"
            v-model="comidaMasiva"
          >
            <option
              v-for="comida in tiposComida"
              :key="comida.valor"
              :value="comida.valor"
            >
              {{ comida.nombre }}
            </option>
          </select>

          <button
            type="button"
            class="boton boton-secundario"
            @click="asignarComidaATodos"
          >
            Asignar a todos
          </button>

        </div>

      </div>

      <!-- Listado de personas -->
      <div class="listado-personal">

        <article
          v-for="persona in personalFijo"
          :key="persona.id"
          class="tarjeta-persona"
        >

          <div class="informacion-persona">

            <div>
              <strong>
                {{ persona.apellido }}, {{ persona.nombre }}
              </strong>

              <p class="texto-suave">
                DNI: {{ persona.dni }}
              </p>

              <div
                class="etiqueta-menu"
                :class="claseMenu(persona.menu_id)"
                >
                <!-- Vegetariano: hoja -->
                <svg
                    v-if="claseMenu(persona.menu_id) === 'menu-vegetariano'"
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
                    v-else-if="claseMenu(persona.menu_id) === 'menu-general'"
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
                    v-else-if="claseMenu(persona.menu_id) === 'menu-celiaco'"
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

                <span>{{ nombreMenu(persona.menu_id) }}</span>
                </div>
            </div>

            <button
              type="button"
              class="boton"
              :class="
                estaSeleccionada(persona.id)
                  ? 'boton-quitar'
                  : 'boton-agregar'
              "
              @click="alternarPersona(persona)"
            >
              {{ estaSeleccionada(persona.id) ? 'Quitar' : 'Agregar' }}
            </button>

          </div>

          <!-- Comidas de la persona -->
          <SelectorComidas
            v-if="estaSeleccionada(persona.id)"
            :comidas="comidasDePersona(persona.id)"
            @actualizar="
              (comidas) => actualizarComidas(persona, comidas)
            "
          />

        </article>

      </div>

    </template>

  </div>
</template>

<style scoped>
.selector-personal {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.encabezado-selector h4 {
  margin: 0 0 8px;
}

.texto-suave {
  color: var(--texto-suave);
  font-size: 0.9rem;
  margin: 4px 0;
}

.asignacion-masiva {
  padding: 16px;
  border: 1px solid var(--borde);
  border-radius: 10px;
}

.asignacion-masiva label {
  display: block;
  font-weight: 600;
  margin-bottom: 10px;
}

.acciones-masivas {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.acciones-masivas select {
  flex: 1;
  min-width: 150px;
  padding: 10px;
  border: 1px solid var(--borde);
  border-radius: 8px;
}

.listado-personal {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tarjeta-persona {
  padding: 16px;
  border: 1px solid var(--borde);
  border-radius: 10px;
}

.informacion-persona {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
}

.boton-agregar {
  background: #078d83;
  color: white;
}

.boton-quitar {
  background: #fce8e8;
  color: #a52a2a;
}

.mensaje-error {
  color: #b42318;
}


/* Estilo base para los tipos de menú */
.etiqueta-menu {
  display: inline-flex;
  align-items: center;
  gap: 7px;

  width: fit-content;
  padding: 6px 12px;
  margin-top: 8px;

  border-radius: 20px;

  font-size: 0.85rem;
  font-weight: 600; /* Seminegrita */

  line-height: 1.2;
}

/* Tamaño de los íconos */
.etiqueta-menu svg {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
}

/* Vegetariano */
.menu-vegetariano {
  background-color: #44e9b9;
  color: #064c3a;
}

/* General */
.menu-general {
  background-color: #901050;
  color: #ffffff;
}

/* Celíaco */
.menu-celiaco {
  background-color: #edeb6e;
  color: #595500;
}

/* Para cualquier menú no reconocido */
.menu-desconocido {
  background-color: #e5e7eb;
  color: #374151;
}



@media (max-width: 600px) {
  .informacion-persona {
    flex-direction: column;
  }

  .informacion-persona button {
    width: 100%;
  }
}
</style>