<script setup>
/**
 * Arco del día en miniatura para la barra del kiosco: el recorrido del sol con una
 * parada por comida, y la comida en curso resaltada. Es decorativo (aria-hidden): el
 * nombre de la comida está escrito al lado.
 */
import { computed } from 'vue'
import { aMinutos } from '@/utils/comidas'
import { useKioscoStore } from '../useKiosco'

const props = defineProps({
  /** id de la comida resaltada. */
  activa: { type: String, required: true },
})

const kiosco = useKioscoStore()

const CENTRO_X = 42
const CENTRO_Y = 34
const RADIO = 32
const INICIO = 6 * 60 // el arco va de las 6 a las 23 h
const FIN = 23 * 60

const paradas = computed(() =>
  kiosco.comidas.map((comida) => {
    const medio = (aMinutos(comida.desde) + aMinutos(comida.hasta)) / 2
    const avance = Math.min(1, Math.max(0, (medio - INICIO) / (FIN - INICIO)))
    const angulo = Math.PI * (1 - avance)
    return {
      id: comida.id,
      x: CENTRO_X + Math.cos(angulo) * RADIO,
      y: CENTRO_Y - Math.sin(angulo) * RADIO,
      activa: comida.id === props.activa,
    }
  }),
)
</script>

<template>
  <svg class="arco" viewBox="0 0 84 40" width="84" height="40" aria-hidden="true">
    <path d="M10 34A32 32 0 0 1 74 34" class="curva" />
    <circle
      v-for="parada in paradas"
      :key="parada.id"
      :cx="parada.x"
      :cy="parada.y"
      :r="parada.activa ? 5.5 : 3.2"
      :class="['parada', { activa: parada.activa }]"
    />
  </svg>
</template>

<style scoped>
.arco {
  flex: none;
}

.curva {
  fill: none;
  stroke: var(--barra);
  stroke-width: 2;
  stroke-dasharray: 3 4;
  stroke-linecap: round;
}

.parada {
  fill: var(--superficie);
  stroke: var(--barra-2);
  stroke-width: 1.8;
}

.parada.activa {
  fill: var(--tinta);
  stroke: var(--tinta);
}
</style>
