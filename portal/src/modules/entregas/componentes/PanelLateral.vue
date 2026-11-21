<script setup>
/**
 * Panel lateral del kiosco (el turno): se abre desde la derecha sobre un velo.
 *
 * Tiene encabezado con el título y la X para cerrar, un cuerpo con scroll (slot por
 * defecto) y un pie (slot "pie"). Es accesible como un diálogo: el foco queda adentro,
 * Escape lo cierra y el foco vuelve a donde estaba.
 */
import { ref, useId } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { useDialogo } from '../useDialogo'

defineProps({
  titulo: { type: String, required: true },
  /** línea de apoyo debajo del título. */
  subtitulo: { type: String, default: '' },
})

const emit = defineEmits(['cerrar'])

const id = useId()
const panel = ref(null)
useDialogo(panel, () => emit('cerrar'))
</script>

<template>
  <Teleport to="body">
    <div class="velo" @click.self="emit('cerrar')">
      <aside
        ref="panel"
        class="panel"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="`${id}-titulo`"
        tabindex="-1"
      >
        <header class="encabezado">
          <div>
            <h2 :id="`${id}-titulo`" class="titulo">{{ titulo }}</h2>
            <p v-if="subtitulo" class="subtitulo">{{ subtitulo }}</p>
          </div>
          <button type="button" class="cerrar" aria-label="Cerrar" @click="emit('cerrar')">
            <IconoLinea nombre="cerrar" :tamano="22" />
          </button>
        </header>
        <div class="cuerpo">
          <slot />
        </div>
        <footer v-if="$slots.pie" class="pie">
          <slot name="pie" />
        </footer>
      </aside>
    </div>
  </Teleport>
</template>

<style scoped>
.velo {
  position: fixed;
  inset: 0;
  z-index: 50;
  display: flex;
  justify-content: flex-end;
  background: var(--velo);
}

.panel {
  display: grid;
  grid-template-rows: auto 1fr auto;
  width: min(560px, 100vw);
  height: 100%;
  background: var(--superficie);
  box-shadow: var(--sombra-modal);
  animation: entrada 0.35s var(--suave);
}

.panel:focus {
  outline: none;
}

.encabezado {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  justify-content: space-between;
  padding: 22px 26px 16px;
  border-bottom: 1px solid var(--borde);
}

.titulo {
  font-size: 20px;
  font-stretch: 118%;
  font-weight: 740;
}

.subtitulo {
  margin: 4px 0 0;
  font-size: 13.5px;
  color: var(--texto-tenue);
}

.cerrar {
  display: grid;
  flex: none;
  width: 48px;
  height: 48px;
  color: var(--texto-suave);
  cursor: pointer;
  background: none;
  border: 0;
  border-radius: 12px;
  place-items: center;
}

.cerrar:hover {
  background: var(--hundido);
}

.cerrar:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.cuerpo {
  display: grid;
  gap: 20px;
  align-content: start;
  padding: 22px 26px;
  overflow-y: auto;
}

.pie {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  padding: 16px 26px calc(16px + env(safe-area-inset-bottom));
  background: var(--superficie-suave);
  border-top: 1px solid var(--borde);
}

@keyframes entrada {
  from {
    opacity: 0;
    transform: translateX(40px);
  }
}
</style>
