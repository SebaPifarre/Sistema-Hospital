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

              <p class="texto-suave">
                Menú: {{ nombreMenu(persona.menu_id) }}
              </p>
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

@media (max-width: 600px) {
  .informacion-persona {
    flex-direction: column;
  }

  .informacion-persona button {
    width: 100%;
  }
}
</style>