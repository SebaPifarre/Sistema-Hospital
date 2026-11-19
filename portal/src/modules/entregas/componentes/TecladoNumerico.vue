<script setup>
/**
 * Teclado numérico en pantalla del kiosco: dígitos del 0 al 9, borrar el último, limpiar y
 * buscar. Reemplaza al teclado del sistema de la tablet.
 *
 * No guarda nada: avisa con eventos y la pantalla actualiza el DNI.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'

defineProps({
  /** deshabilita todo el teclado (por ejemplo, sin conexión). */
  deshabilitado: { type: Boolean, default: false },
  /** deshabilita "Buscar" (por ejemplo, mientras el DNI está incompleto). */
  buscarDeshabilitado: { type: Boolean, default: false },
  /** muestra "Buscando…" en el botón. */
  buscando: { type: Boolean, default: false },
})

defineEmits(['digito', 'borrar', 'limpiar', 'buscar'])

const DIGITOS = ['1', '2', '3', '4', '5', '6', '7', '8', '9']
</script>

<template>
  <div class="teclado" role="group" aria-label="Teclado numérico">
    <button
      v-for="digito in DIGITOS"
      :key="digito"
      type="button"
      class="tecla numeros"
      :disabled="deshabilitado"
      @click="$emit('digito', digito)"
    >
      {{ digito }}
    </button>
    <button
      type="button"
      class="tecla tecla-funcion"
      :disabled="deshabilitado"
      aria-label="Borrar el último dígito"
      @click="$emit('borrar')"
    >
      ⌫
    </button>
    <button
      type="button"
      class="tecla numeros"
      :disabled="deshabilitado"
      @click="$emit('digito', '0')"
    >
      0
    </button>
    <button
      type="button"
      class="tecla tecla-funcion"
      :disabled="deshabilitado"
      @click="$emit('limpiar')"
    >
      Limpiar
    </button>
    <button
      type="button"
      class="boton boton-primario tecla-buscar"
      :disabled="deshabilitado || buscarDeshabilitado || buscando"
      @click="$emit('buscar')"
    >
      <IconoLinea nombre="buscar" :tamano="26" />
      {{ buscando ? 'Buscando…' : 'Buscar' }}
    </button>
  </div>
</template>

<style scoped>
.teclado {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.tecla {
  min-height: 74px;
  font: inherit;
  font-size: 30px;
  font-stretch: 108%;
  font-weight: 660;
  color: var(--texto);
  touch-action: manipulation; /* sin zoom por doble toque */
  background: var(--superficie);
  border: 0;
  border-radius: 16px;
  box-shadow:
    0 3px 0 var(--borde-fuerte),
    0 8px 16px -12px rgb(22 61 80 / 50%);
  cursor: pointer;
  transition:
    transform 0.15s,
    background-color 0.15s;
}

.tecla:active:not(:disabled) {
  background: var(--celeste-fondo);
  box-shadow: none;
  transform: translateY(2px);
}

.tecla:focus-visible {
  outline: none;
  box-shadow:
    0 3px 0 var(--borde-fuerte),
    var(--foco);
}

.tecla:disabled {
  opacity: 0.45;
  cursor: default;
}

.tecla-funcion {
  font-size: 15.5px;
  font-stretch: 100%;
  color: var(--texto-suave);
  background: var(--superficie-suave);
}

.tecla-buscar {
  grid-column: 1 / -1;
  min-height: 66px;
  font-size: 19px;
  border-radius: 16px;
  touch-action: manipulation;
}

@media (width <= 760px) {
  .tecla {
    min-height: 64px;
  }
}
</style>
