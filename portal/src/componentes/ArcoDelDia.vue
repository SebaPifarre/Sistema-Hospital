<script setup>
/**
 * El arco del día (maqueta v3): el recorrido del sol de 6 a 23 h, con una parada por comida.
 *
 * Funciona con el reloj del dispositivo y se actualiza solo cada 20 segundos:
 * el sol marca la hora, lo transcurrido queda en trazo lleno, la comida en curso
 * se resalta en marino y debajo de la hora se lee qué se sirve ahora (o qué viene).
 * Al pasar el mouse por una comida, esa línea muestra su horario.
 *
 * Está pensado para ir sobre el celeste de la barra (login y kiosco).
 *
 * @example
 * <ArcoDelDia />
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import IconoLinea from './IconoLinea.vue'
import { useConfiguracionStore } from '@/stores/configuracion'
import { aMinutos, obtenerComidas } from '@/utils/comidas'

const props = defineProps({
  /** comidas con su horario: [{ id, nombre, icono, desde: 'HH:MM', hasta: 'HH:MM' }] */
  comidas: { type: Array, default: null },
})
const configuracion = useConfiguracionStore()
const comidas = computed(() => props.comidas ?? obtenerComidas(configuracion))

// geometría, en unidades del viewBox
const ANCHO = 600
const ALTO = 252
const CX = ANCHO / 2
const CY = 240
const RADIO = 186
const RADIO_ETIQUETA = RADIO + 44
const INICIO = 6 * 60 // el arco va de las 6 a las 23
const FIN = 23 * 60

const ahora = ref(new Date())
const enfocada = ref(null) // comida bajo el mouse
let reloj = null

onMounted(() => {
  reloj = setInterval(() => (ahora.value = new Date()), 20_000)
})
onBeforeUnmount(() => clearInterval(reloj))

const minutos = computed(() => ahora.value.getHours() * 60 + ahora.value.getMinutes())
const hora = computed(() =>
  ahora.value.toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }),
)

/**
 * Punto del arco que corresponde a una hora.
 *
 * @param {number} min - minutos desde la medianoche (fuera del rango 6–23 h queda en un extremo).
 * @param {number} [radio] - distancia al centro del arco.
 * @returns {{x: number, y: number, cos: number}} coordenadas y coseno del ángulo.
 */
function punto(min, radio = RADIO) {
  const avance = Math.min(1, Math.max(0, (min - INICIO) / (FIN - INICIO)))
  const angulo = Math.PI * (1 - avance)
  return {
    x: CX + Math.cos(angulo) * radio,
    y: CY - Math.sin(angulo) * radio,
    cos: Math.cos(angulo),
  }
}

/**
 * Trazo SVG del arco entre dos horas.
 *
 * @param {number} desde - minutos desde la medianoche.
 * @param {number} hasta - minutos desde la medianoche.
 * @returns {string} atributo d de un <path>.
 */
function tramo(desde, hasta) {
  const a = punto(desde)
  const b = punto(hasta)
  return `M${a.x.toFixed(1)} ${a.y.toFixed(1)} A${RADIO} ${RADIO} 0 0 1 ${b.x.toFixed(1)} ${b.y.toFixed(1)}`
}

const recorrido = tramo(INICIO, FIN)
const transcurrido = computed(() =>
  minutos.value > INICIO ? tramo(INICIO, Math.min(minutos.value, FIN)) : null,
)
const sol = computed(() => punto(minutos.value))

const paradas = computed(() =>
  comidas.value.map((comida) => {
    const desde = aMinutos(comida.desde)
    const hasta = aMinutos(comida.hasta)
    const medio = (desde + hasta) / 2
    const etiqueta = punto(medio, RADIO_ETIQUETA)
    let estado = 'proxima'
    if (minutos.value >= hasta) estado = 'pasada'
    else if (minutos.value >= desde) estado = 'actual'
    return {
      ...comida,
      estado,
      tramo: tramo(desde, hasta),
      centro: punto(medio),
      etiqueta,
      ancla: etiqueta.cos < -0.3 ? 'end' : etiqueta.cos > 0.3 ? 'start' : 'middle',
    }
  }),
)

// lo que se lee debajo de la hora
const leyenda = computed(() => {
  if (enfocada.value)
    return `${enfocada.value.nombre} de ${enfocada.value.desde} a ${enfocada.value.hasta}`
  const actual = paradas.value.find((p) => p.estado === 'actual')
  if (actual) return `${actual.nombre} hasta las ${actual.hasta}`
  const proxima = paradas.value.find((p) => p.estado === 'proxima')
  if (proxima) return `${proxima.nombre} a las ${proxima.desde}`
  const primera = paradas.value[0]
  return `${primera.nombre} mañana a las ${primera.desde}`
})
</script>

<template>
  <div class="arco" role="img" :aria-label="`Son las ${hora}. ${leyenda}.`">
    <svg :viewBox="`0 0 ${ANCHO} ${ALTO}`" aria-hidden="true">
      <path class="recorrido" :d="recorrido" />
      <path
        v-for="p in paradas"
        :key="`tramo-${p.id}`"
        class="ventana"
        :class="p.estado"
        :d="p.tramo"
      />
      <path v-if="transcurrido" class="transcurrido" :d="transcurrido" pathLength="1" />

      <!-- el sol va antes que las paradas: si cae sobre una, no tapa su ícono -->
      <g class="sol" :style="{ transform: `translate(${sol.x}px, ${sol.y}px)` }">
        <circle class="resplandor" r="13" />
        <circle class="centro" r="6.5" />
      </g>

      <g
        v-for="p in paradas"
        :key="p.id"
        class="parada"
        :class="p.estado"
        @pointerenter="enfocada = p"
        @pointerleave="enfocada = null"
      >
        <circle
          v-if="p.estado === 'actual'"
          class="halo"
          :cx="p.centro.x"
          :cy="p.centro.y"
          r="27"
        />
        <circle class="disco" :cx="p.centro.x" :cy="p.centro.y" r="19" />
        <IconoLinea :nombre="p.icono" :tamano="20" :x="p.centro.x - 10" :y="p.centro.y - 10" />
        <text
          class="etiqueta"
          :x="p.etiqueta.x"
          :y="p.etiqueta.y"
          :text-anchor="p.ancla"
          dy="0.35em"
        >
          {{ p.nombre }}
        </text>
      </g>
    </svg>

    <div class="lectura">
      <p class="hora">{{ hora }}</p>
      <p class="leyenda">{{ leyenda }}</p>
    </div>
  </div>
</template>

<style scoped>
.arco {
  position: relative;
  container-type: inline-size;
  color: var(--tinta);
}

svg {
  display: block;
  width: 100%;
  height: auto;
  overflow: visible;
}

/* el camino del sol: punteado, y lleno en lo que ya pasó del día */
.recorrido {
  fill: none;
  stroke: rgb(13 42 71 / 30%);
  stroke-width: 2;
  stroke-dasharray: 2 7;
  stroke-linecap: round;
}

.transcurrido {
  fill: none;
  stroke: #fff;
  stroke-width: 3;
  stroke-linecap: round;
  stroke-dasharray: 1;
  animation: dibujar 1.4s cubic-bezier(0.2, 0.7, 0.2, 1) both;
}

/* el horario de cada comida, como un tramo grueso del arco */
.ventana {
  fill: none;
  stroke-width: 10;
  stroke-linecap: round;
  stroke: rgb(255 255 255 / 45%);
}

.ventana.pasada {
  stroke: rgb(255 255 255 / 80%);
}

.ventana.actual {
  stroke: var(--tinta);
}

/* paradas: un disco con el ícono de la comida y su nombre afuera del arco */
.parada {
  cursor: default;
}

.disco {
  fill: #fff;
  stroke: rgb(13 42 71 / 12%);
  stroke-width: 1;
}

.parada :deep(svg) {
  color: var(--tinta);
  overflow: visible;
}

.parada.pasada .disco {
  fill: rgb(255 255 255 / 65%);
}

.parada.pasada :deep(svg),
.parada.pasada .etiqueta {
  opacity: 0.6;
}

.parada.actual .disco {
  fill: var(--tinta);
  stroke: none;
}

.parada.actual :deep(svg) {
  color: #fff;
}

.halo {
  fill: none;
  stroke: rgb(255 255 255 / 60%);
  stroke-width: 2;
}

.etiqueta {
  fill: var(--tinta);
  font-family: var(--fuente);
  font-size: 15px;
  font-weight: 650;
}

.parada.actual .etiqueta {
  font-weight: 780;
  font-stretch: 112%;
}

/* el sol: la hora actual sobre el arco */
.sol {
  transition: transform 1s cubic-bezier(0.2, 0.7, 0.2, 1);
}

.sol circle {
  animation: aparecer 0.4s 1.2s both;
}

.resplandor {
  fill: rgb(255 255 255 / 40%);
}

.centro {
  fill: #fff;
  stroke: var(--tinta);
  stroke-width: 2.5;
}

/* la hora y lo que se sirve, adentro del arco */
.lectura {
  position: absolute;
  left: 50%;
  bottom: 0;
  transform: translateX(-50%);
  text-align: center;
  white-space: nowrap;
}

.hora {
  margin: 0;
  font-size: clamp(40px, 13cqi, 84px);
  font-weight: 760;
  font-stretch: 125%;
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.02em;
  line-height: 1;
}

.leyenda {
  margin: 8px 0 0;
  font-size: clamp(14px, 3cqi, 17px);
  font-weight: 620;
  color: rgb(13 42 71 / 85%);
}

/* en anchos chicos el SVG se achica: los nombres crecen para seguir legibles */
@container (max-width: 460px) {
  .etiqueta {
    font-size: 23px;
  }
}
@keyframes dibujar {
  from {
    stroke-dashoffset: 1;
  }
}

@keyframes aparecer {
  from {
    opacity: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  .transcurrido,
  .sol circle {
    animation: none;
  }

  .sol {
    transition: none;
  }
}
</style>
