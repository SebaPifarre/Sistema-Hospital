<script setup>
/**
 * Dibuja los avisos flotantes del store de avisos.
 *
 * Va una sola vez, en App.vue, para que los avisos se vean en cualquier pantalla
 * (con el layout o sin él). Arriba a la derecha en escritorio; abajo en el celular,
 * por encima de la barra de secciones. Se muestran hasta 3 a la vez: los más nuevos.
 */
import { computed } from 'vue'
import { useAvisosStore } from '@/stores/avisos'

const avisos = useAvisosStore()

const visibles = computed(() => avisos.lista.slice(-3))
</script>

<template>
  <div class="avisos" aria-live="polite">
    <TransitionGroup name="aviso">
      <div
        v-for="aviso in visibles"
        :key="aviso.id"
        class="aviso-flotante"
        :class="`flotante-${aviso.tipo}`"
        :role="aviso.tipo === 'error' ? 'alert' : 'status'"
      >
        <p class="mensaje">
          {{ aviso.mensaje }}
          <span v-if="aviso.veces > 1" class="veces">×{{ aviso.veces }}</span>
        </p>
        <div class="acciones">
          <button v-if="aviso.reintentable" type="button" class="reintentar" @click="avisos.reintentar(aviso.id)">
            Reintentar
          </button>
          <button type="button" class="cerrar" aria-label="Cerrar aviso" @click="avisos.cerrar(aviso.id)">×</button>
        </div>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.avisos {
  position: fixed;
  z-index: 50;
  left: 16px;
  right: 16px;
  /* en el celular, por encima de la barra inferior de secciones */
  bottom: calc(84px + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 8px;
  pointer-events: none;
}

.aviso-flotante {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 12px 12px 16px;
  background: var(--superficie);
  border: 1px solid var(--borde);
  border-left-width: 4px;
  border-radius: var(--radio-chico);
  box-shadow: var(--sombra);
  pointer-events: auto;
}

.flotante-error {
  border-left-color: var(--rechazado);
}

.flotante-exito {
  border-left-color: var(--autorizado);
}

.flotante-info {
  border-left-color: var(--revisar);
}

.mensaje {
  flex: 1;
  margin: 0;
  font-size: 0.92rem;
}

.veces {
  margin-left: 4px;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--texto-tenue);
}

.acciones {
  display: flex;
  align-items: center;
  gap: 4px;
}

.reintentar {
  padding: 6px 12px;
  font: inherit;
  font-size: 0.85rem;
  font-weight: 700;
  color: #fff;
  background: var(--marino);
  border: 0;
  border-radius: 8px;
  cursor: pointer;
}

.cerrar {
  width: 32px;
  height: 32px;
  font-size: 1.3rem;
  line-height: 1;
  color: var(--texto-tenue);
  background: none;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
}

.cerrar:hover {
  background: var(--superficie-suave);
}

.reintentar:focus-visible,
.cerrar:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

/* entrada y salida */
.aviso-enter-active,
.aviso-leave-active {
  transition:
    opacity 0.2s,
    transform 0.2s;
}

.aviso-enter-from,
.aviso-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

/* en escritorio: arriba a la derecha, debajo de la barra superior */
@media (min-width: 1024px) {
  .avisos {
    left: auto;
    right: 24px;
    bottom: auto;
    top: 76px;
    width: 380px;
  }

  .aviso-enter-from,
  .aviso-leave-to {
    transform: translateX(16px);
  }
}
</style>
