<script setup>
/**
 * Teclado de letras en pantalla del kiosco, para buscar por nombre o apellido.
 *
 * Tiene la Ñ, una tecla de espacio, "Limpiar" y borrar. Nunca abre el teclado del sistema.
 */
defineProps({
  /** deshabilita todo el teclado (por ejemplo, sin conexión). */
  deshabilitado: { type: Boolean, default: false },
})

defineEmits(['letra', 'borrar', 'limpiar'])

const FILAS = [
  ['Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P'],
  ['A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'Ñ'],
  ['Z', 'X', 'C', 'V', 'B', 'N', 'M'],
]
</script>

<template>
  <div class="teclado" role="group" aria-label="Teclado de letras">
    <div v-for="(fila, i) in FILAS" :key="i" class="fila">
      <button
        v-for="letra in fila"
        :key="letra"
        type="button"
        class="tecla"
        :disabled="deshabilitado"
        @click="$emit('letra', letra)"
      >
        {{ letra }}
      </button>
    </div>
    <div class="fila">
      <button
        type="button"
        class="tecla tecla-funcion ancha"
        :disabled="deshabilitado"
        @click="$emit('limpiar')"
      >
        Limpiar
      </button>
      <button
        type="button"
        class="tecla tecla-funcion espacio"
        :disabled="deshabilitado"
        @click="$emit('letra', ' ')"
      >
        espacio
      </button>
      <button
        type="button"
        class="tecla tecla-funcion ancha"
        :disabled="deshabilitado"
        aria-label="Borrar la última letra"
        @click="$emit('borrar')"
      >
        ⌫
      </button>
    </div>
  </div>
</template>

<style scoped>
.teclado {
  display: grid;
  gap: 6px;
}

.fila {
  display: flex;
  gap: 5px;
  justify-content: center;
}

.tecla {
  flex: 1 1 0;
  min-width: 48px; /* área táctil mínima de 48 px */
  max-width: 62px;
  min-height: 52px;
  font: inherit;
  font-size: 18px;
  font-weight: 640;
  color: var(--texto);
  touch-action: manipulation;
  background: var(--superficie);
  border: 0;
  border-radius: 10px;
  box-shadow:
    0 3px 0 var(--borde-fuerte),
    0 8px 16px -12px rgb(22 61 80 / 50%);
  cursor: pointer;
  transition: transform 0.15s;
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
  font-size: 15px;
  color: var(--texto-suave);
  background: var(--superficie-suave);
}

.ancha {
  flex: 0 0 96px;
  max-width: none;
}

.espacio {
  flex: 1 1 0;
  max-width: none;
}
</style>
