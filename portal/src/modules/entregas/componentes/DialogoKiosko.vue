<script setup>
/**
 * Diálogo del kiosco (confirmar la entrega, cambiar la comida, cerrar sesión).
 *
 * Va sobre un velo, con el título, una línea de ayuda y un ícono en un cuadro de color
 * según el tono. El contenido va en el slot por defecto y los botones en el slot "pie"
 * (cancelar primero). Es accesible: role="dialog", el foco queda adentro, Escape lo
 * cierra y el foco vuelve a donde estaba. Se dibuja en <body> para no quedar cortado por
 * el contenedor de la pantalla.
 */
import { ref, useId } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { useDialogo } from '../useDialogo'

defineProps({
  titulo: { type: String, required: true },
  /** línea de ayuda debajo del título. */
  descripcion: { type: String, default: '' },
  /** ícono del cuadro del encabezado (nombre de IconoLinea). */
  icono: { type: String, default: 'info' },
  /** color del cuadro del ícono: info (celeste), peligro (rojo) u ok (verde). */
  tono: { type: String, default: 'info' },
  /** versión ancha (760 px). */
  ancho: { type: Boolean, default: false },
})

const emit = defineEmits(['cerrar'])

const id = useId()
const dialogo = ref(null)
useDialogo(dialogo, () => emit('cerrar'))
</script>

<template>
  <Teleport to="body">
    <div class="velo" @click.self="emit('cerrar')">
      <div
        ref="dialogo"
        class="dialogo"
        :class="{ ancho }"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="`${id}-titulo`"
        :aria-describedby="descripcion ? `${id}-desc` : undefined"
        tabindex="-1"
      >
        <header class="encabezado">
          <span class="cuadro" :class="`tono-${tono}`">
            <IconoLinea :nombre="icono" :tamano="24" />
          </span>
          <div>
            <h2 :id="`${id}-titulo`" class="titulo">{{ titulo }}</h2>
            <p v-if="descripcion" :id="`${id}-desc`" class="descripcion">{{ descripcion }}</p>
          </div>
        </header>
        <slot />
        <footer v-if="$slots.pie" class="pie">
          <slot name="pie" />
        </footer>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.velo {
  position: fixed;
  inset: 0;
  z-index: 60;
  display: grid;
  padding: 20px;
  background: var(--velo);
  place-items: center;
}

.dialogo {
  display: grid;
  gap: 18px;
  width: min(560px, 100%);
  max-height: calc(100dvh - 40px);
  padding: 26px 28px 24px;
  overflow-y: auto;
  background: var(--superficie);
  border-radius: 20px;
  box-shadow: var(--sombra-modal);
  animation: entrada 0.35s var(--resorte);
}

.dialogo.ancho {
  width: min(760px, 100%);
}

.dialogo:focus {
  outline: none;
}

.encabezado {
  display: flex;
  gap: 14px;
  align-items: flex-start;
}

.cuadro {
  display: grid;
  flex: none;
  width: 44px;
  height: 44px;
  place-items: center;
  border-radius: 12px;
}

.tono-info {
  color: var(--datos);
  background: var(--celeste-fondo);
}

.tono-peligro {
  color: var(--rechazado);
  background: var(--rechazado-fondo);
}

.tono-ok {
  color: var(--autorizado);
  background: var(--autorizado-fondo);
}

.titulo {
  font-size: 20px;
  font-stretch: 118%;
  font-weight: 740;
}

.descripcion {
  margin: 4px 0 0;
  font-size: 14.5px;
  color: var(--texto-suave);
}

.pie {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: flex-end;
}

@keyframes entrada {
  from {
    opacity: 0;
    transform: translateY(14px) scale(0.96);
  }
}

@media (width <= 767px) {
  .dialogo {
    padding: 22px 20px;
  }
}
</style>
