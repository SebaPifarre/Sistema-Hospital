<script setup>
/**
 * Pantalla completa de «Entrega registrada».
 *
 * Muestra la marca de éxito (el anillo y el tilde se dibujan), repite el verbo del botón,
 * lista quién recibió qué menú por si hay que revisar la bandeja y deja «Siguiente persona»
 * para no esperar la cuenta regresiva. A los 5 segundos vuelve sola a la búsqueda. La
 * animación se apaga con prefers-reduced-motion.
 */
import { onBeforeUnmount, onMounted, ref, useId } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { useDialogo } from '../useDialogo'
import EtiquetaMenu from './EtiquetaMenu.vue'

const SEGUNDOS = 5

defineProps({
  /** texto del resumen, por ejemplo «2 almuerzos a las 12:41. Retiró Ana Martínez.». */
  resumen: { type: String, required: true },
  /** quién recibió qué menú: [{ id, nombre, menu }]. */
  personas: { type: Array, required: true },
})

const emit = defineEmits(['siguiente'])

const id = useId()
const raiz = ref(null)
const restantes = ref(SEGUNDOS)
let temporizador = null

useDialogo(raiz, () => emit('siguiente'))

onMounted(() => {
  temporizador = setInterval(() => {
    restantes.value -= 1
    if (restantes.value <= 0) {
      clearInterval(temporizador)
      emit('siguiente')
    }
  }, 1000)
})

onBeforeUnmount(() => clearInterval(temporizador))
</script>

<template>
  <Teleport to="body">
    <div
      ref="raiz"
      class="pantalla"
      role="alertdialog"
      aria-modal="true"
      :aria-labelledby="`${id}-titulo`"
      :aria-describedby="`${id}-resumen`"
      tabindex="-1"
    >
      <svg class="marca" viewBox="0 0 168 168" aria-hidden="true">
        <circle class="destello" cx="84" cy="84" r="78" />
        <circle class="anillo" cx="84" cy="84" r="72" />
        <path class="tilde" d="M52 88l22 22 44-48" />
      </svg>
      <h1 :id="`${id}-titulo`" class="titulo">Entrega registrada</h1>
      <p :id="`${id}-resumen`" class="resumen">{{ resumen }}</p>
      <ul class="chips" aria-label="Quién recibió qué menú">
        <li v-for="persona in personas" :key="persona.id" class="chip">
          {{ persona.nombre }}
          <EtiquetaMenu v-if="persona.menu" :menu="persona.menu" />
        </li>
      </ul>
      <button
        type="button"
        class="boton boton-primario siguiente"
        data-foco-inicial
        @click="emit('siguiente')"
      >
        <IconoLinea nombre="buscar" :tamano="22" />
        Siguiente persona
      </button>
      <p class="cuenta numeros">
        <span class="reloj" aria-hidden="true">{{ restantes }}</span>
        La búsqueda vuelve sola en {{ restantes }} s
      </p>
    </div>
  </Teleport>
</template>

<style scoped>
.pantalla {
  position: fixed;
  inset: 0;
  z-index: 70;
  display: grid;
  gap: 14px;
  align-content: center;
  justify-items: center;
  padding: 24px;
  text-align: center;
  background: color-mix(in srgb, var(--fondo) 92%, transparent);
  backdrop-filter: blur(8px);
  animation: aparecer 0.3s var(--suave);
}

.pantalla:focus {
  outline: none;
}

.marca {
  width: 168px;
  height: 168px;
}

.destello {
  fill: none;
  stroke: var(--celeste);
  stroke-width: 2;
  opacity: 0.6;
}

.anillo {
  fill: none;
  stroke: var(--autorizado-solido);
  stroke-width: 7;
  stroke-linecap: round;
  stroke-dasharray: 453;
  stroke-dashoffset: 453;
  transform: rotate(-90deg);
  transform-origin: center;
  animation: dibujar 0.9s var(--suave) forwards;
}

.tilde {
  fill: none;
  stroke: var(--autorizado-solido);
  stroke-width: 9;
  stroke-linecap: round;
  stroke-linejoin: round;
  stroke-dasharray: 100;
  stroke-dashoffset: 100;
  animation: dibujar 0.5s 0.7s var(--suave) forwards;
}

.titulo {
  font-size: 40px;
  font-stretch: 125%;
  font-weight: 780;
  letter-spacing: -0.022em;
}

.resumen {
  margin: 0;
  font-size: 18px;
  color: var(--texto-suave);
}

.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  max-width: 720px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.chip {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  padding: 8px 13px;
  font-size: 15px;
  font-weight: 600;
  background: var(--superficie);
  border-radius: 999px;
  box-shadow: var(--sombra);
}

.siguiente {
  min-width: 280px;
  min-height: 64px;
  font-size: 19px;
  border-radius: 14px;
  touch-action: manipulation;
}

.cuenta {
  display: inline-flex;
  gap: 10px;
  align-items: center;
  margin: 0;
  font-size: 14px;
  color: var(--texto-tenue);
}

.reloj {
  display: grid;
  width: 28px;
  height: 28px;
  font-weight: 700;
  color: var(--texto-suave);
  border: 2px solid var(--borde-fuerte);
  border-radius: 50%;
  place-items: center;
}

@keyframes dibujar {
  to {
    stroke-dashoffset: 0;
  }
}

@keyframes aparecer {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
}

@media (prefers-reduced-motion: reduce) {
  .anillo,
  .tilde {
    animation: none;
    stroke-dashoffset: 0;
  }
}
</style>
