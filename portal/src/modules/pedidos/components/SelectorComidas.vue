<script setup>
import { computed } from 'vue'

// Recibimos las comidas seleccionadas desde el componente padre.
const props = defineProps({
  comidas: {
    type: Array,
    /** Crea una selección vacía por instancia cuando no se reciben comidas. */
    default: () => [],
  },
})

// Avisamos al padre cuando cambia la selección.
const emit = defineEmits(['actualizar'])

const tiposComida = [
  { valor: 'desayuno', nombre: 'Desayuno' },
  { valor: 'almuerzo', nombre: 'Almuerzo' },
  { valor: 'merienda', nombre: 'Merienda' },
  { valor: 'cena', nombre: 'Cena' },
]

// Permite saber si están seleccionadas todas las comidas.
const todasSeleccionadas = computed(() =>
  tiposComida.every((comida) =>
    props.comidas.includes(comida.valor)
  )
)

/**
 * Agrega o quita una comida de la selección.
 */
function alternarComida(tipoComida) {
  const nuevasComidas = [...props.comidas]

  const indice = nuevasComidas.indexOf(tipoComida)

  if (indice === -1) {
    nuevasComidas.push(tipoComida)
  } else {
    nuevasComidas.splice(indice, 1)
  }

  emit('actualizar', nuevasComidas)
}

/**
 * Selecciona las cuatro comidas o las desmarca.
 */
function alternarTodas() {
  if (todasSeleccionadas.value) {
    emit('actualizar', [])
  } else {
    emit(
      'actualizar',
      tiposComida.map((comida) => comida.valor)
    )
  }
}
</script>

<template>
  <div class="selector-comidas">

    <div class="encabezado-comidas">
      <span class="titulo-comidas">
        Comidas a solicitar
      </span>

      <button
        type="button"
        class="boton-todas"
        @click="alternarTodas"
      >
        {{ todasSeleccionadas ? 'Desmarcar todas' : 'Todas las comidas' }}
      </button>
    </div>

    <div class="opciones-comidas">
      <label
        v-for="comida in tiposComida"
        :key="comida.valor"
        class="opcion-comida"
      >
        <input
          type="checkbox"
          :checked="comidas.includes(comida.valor)"
          @change="alternarComida(comida.valor)"
        />

        <span>{{ comida.nombre }}</span>
      </label>
    </div>

  </div>
</template>

<style scoped>
.selector-comidas {
  margin-top: 12px;
  padding: 14px;
  border: 1px solid var(--borde);
  border-radius: 8px;
}

.encabezado-comidas {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}

.titulo-comidas {
  font-weight: 600;
}

.boton-todas {
  border: none;
  background: transparent;
  color: #078d83;
  cursor: pointer;
  font-size: 0.85rem;
  text-decoration: underline;
}

.opciones-comidas {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.opcion-comida {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
}

.opcion-comida input {
  cursor: pointer;
}
</style>