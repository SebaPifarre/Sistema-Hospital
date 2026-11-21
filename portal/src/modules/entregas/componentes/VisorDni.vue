<script setup>
/**
 * Visor del DNI del kiosco: muestra los dígitos que se van tocando en el teclado en pantalla.
 *
 * No es un campo de texto: así nunca se abre el teclado del sistema de la tablet. Los
 * dígitos van con puntos y en números tabulares, con un cursor que parpadea y el contador
 * «7/8» abajo. Si el DNI no se encontró, el borde se pone rojo y el visor tiembla.
 */
import { computed } from 'vue'
import { DNI_MAXIMO } from '../validaciones'
import { formatoDni } from '@/utils/formatos'

const props = defineProps({
  /** dígitos ingresados. */
  valor: { type: String, default: '' },
  /** marca el visor como error (DNI inexistente o inválido). */
  error: { type: Boolean, default: false },
  /** id del elemento que explica el error, para los lectores de pantalla. */
  idMensaje: { type: String, default: '' },
})

const visible = computed(() => formatoDni(props.valor))
</script>

<template>
  <div class="visor" :class="{ error }">
    <output
      class="digitos numeros"
      aria-label="DNI ingresado"
      :aria-describedby="idMensaje || undefined"
      :aria-invalid="error ? 'true' : 'false'"
    >
      <span v-if="valor">{{ visible }}</span>
      <span v-else class="placeholder">Ingresá el DNI</span>
      <span class="cursor" aria-hidden="true" />
    </output>
    <span class="contador numeros" aria-hidden="true">{{ valor.length }}/{{ DNI_MAXIMO }}</span>
  </div>
</template>

<style scoped>
.visor {
  position: relative;
  display: grid;
  min-height: 92px;
  place-items: center;
  background: var(--superficie);
  border: 2px solid var(--datos);
  border-radius: 18px;
  box-shadow:
    var(--sombra),
    0 0 0 5px color-mix(in srgb, var(--datos) 16%, transparent);
}

.visor.error {
  border-color: var(--rechazado-solido);
  box-shadow: var(--sombra);
  animation: temblor 0.42s;
}

.digitos {
  display: inline-flex;
  align-items: center;
  font-size: 46px;
  font-weight: 740;
  font-stretch: 112%;
  line-height: 1;
  color: var(--texto);
}

.placeholder {
  font-size: 28px;
  font-weight: 500;
  font-stretch: 100%;
  color: var(--texto-tenue);
}

.cursor {
  width: 3px;
  height: 46px;
  margin-left: 4px;
  background: var(--datos);
  animation: parpadeo 1s steps(1) infinite;
}

.contador {
  position: absolute;
  right: 14px;
  bottom: 8px;
  font-size: 12.5px;
  color: var(--texto-tenue);
}

@keyframes parpadeo {
  50% {
    opacity: 0;
  }
}

@keyframes temblor {
  20%,
  60% {
    transform: translateX(-7px);
  }
  40%,
  80% {
    transform: translateX(7px);
  }
}

@media (width <= 760px) {
  .visor {
    min-height: 80px;
  }

  .digitos {
    font-size: 38px;
  }
}
</style>
