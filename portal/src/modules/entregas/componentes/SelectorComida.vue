<script setup>
/**
 * Selector de la comida a entregar (desayuno, almuerzo, merienda o cena).
 *
 * Marca la comida en curso, que se elige sola según la hora y se puede cambiar a mano.
 * Cada opción lleva el ícono y el color de su comida.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'

defineProps({
  /** lista de COMIDAS (utils/comidas). */
  comidas: { type: Array, required: true },
  /** id de la comida elegida. */
  modelValue: { type: String, required: true },
  /** id de la comida que corresponde a la hora actual. */
  enCurso: { type: String, default: '' },
})

defineEmits(['update:modelValue'])
</script>

<template>
  <div class="selector" role="group" aria-label="Comida a entregar">
    <button
      v-for="comida in comidas"
      :key="comida.id"
      type="button"
      class="opcion"
      :class="`opcion-${comida.id}`"
      :aria-pressed="modelValue === comida.id"
      @click="$emit('update:modelValue', comida.id)"
    >
      <IconoLinea :nombre="comida.icono" :tamano="28" />
      <span>{{ comida.nombre }}</span>
      <span v-if="enCurso === comida.id" class="ahora">Ahora</span>
    </button>
  </div>
</template>

<style scoped>
.selector {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
}

.opcion {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  min-height: 64px;
  padding: 0 14px;
  font: inherit;
  font-size: 1.1rem;
  font-weight: 650;
  color: var(--texto);
  background: var(--superficie);
  border: 2px solid var(--borde);
  border-radius: var(--radio-chico);
  cursor: pointer;
  touch-action: manipulation;
}

.opcion-desayuno {
  --color: var(--desayuno);
}
.opcion-almuerzo {
  --color: var(--almuerzo);
}
.opcion-merienda {
  --color: var(--merienda);
}
.opcion-cena {
  --color: var(--cena);
}

.opcion :deep(svg) {
  color: var(--color);
}

.opcion[aria-pressed='true'] {
  border-color: var(--color);
  background: color-mix(in srgb, var(--color) 14%, var(--superficie));
}

.opcion:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.ahora {
  position: absolute;
  top: -9px;
  right: 10px;
  padding: 1px 8px;
  font-size: 0.72rem;
  font-weight: 700;
  color: var(--sobre-activo);
  background: var(--activo);
  border-radius: 999px;
}
</style>
