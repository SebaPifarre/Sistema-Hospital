<script setup>
/**
 * Teclado numérico en pantalla del kiosco: dígitos del 0 al 9, borrar el último,
 * limpiar y buscar. Reemplaza al teclado del sistema de la tablet.
 *
 * No guarda nada: avisa con eventos y la pantalla actualiza el DNI.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'

defineProps({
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
      class="tecla"
      @click="$emit('digito', digito)"
    >
      {{ digito }}
    </button>
    <button
      type="button"
      class="tecla tecla-funcion"
      aria-label="Borrar el último dígito"
      @click="$emit('borrar')"
    >
      ⌫
    </button>
    <button type="button" class="tecla" @click="$emit('digito', '0')">0</button>
    <button type="button" class="tecla tecla-funcion" @click="$emit('limpiar')">Limpiar</button>
    <button
      type="button"
      class="boton boton-primario tecla-buscar"
      :disabled="buscarDeshabilitado || buscando"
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
  gap: 12px;
}

.tecla {
  min-height: 68px;
  font: inherit;
  font-size: 1.7rem;
  font-weight: 650;
  color: var(--texto);
  background: var(--superficie);
  border: 1.5px solid var(--borde);
  border-radius: var(--radio-chico);
  box-shadow: var(--sombra-boton);
  cursor: pointer;
  touch-action: manipulation; /* sin zoom por doble toque */
}

.tecla:active {
  background: var(--hundido);
}

.tecla:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.tecla-funcion {
  font-size: 1.15rem;
  color: var(--texto-suave);
  background: var(--superficie-suave);
}

.tecla-buscar {
  grid-column: 1 / -1;
  min-height: 68px;
  font-size: 1.3rem;
}
</style>
