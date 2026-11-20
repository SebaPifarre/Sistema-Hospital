<script setup>
defineProps({
  personaEliminando: { type: Object, required: true },
  eliminandoPersona: { type: Boolean, required: true },
  errorEliminacion: { type: String, required: true }
})

const emit = defineEmits(['cerrar', 'confirmar'])
</script>

<template>
    <div
      class="fondo-modal"
      @click.self="emit('cerrar')"
    >
      <div
        class="modal-personal tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-eliminacion"
      >
        <h2 id="titulo-eliminacion">
          Eliminar personal fijo
        </h2>

        <p>
          ¿Estás seguro de que querés eliminar a
          <strong>
            {{ personaEliminando.nombre }}
            {{ personaEliminando.apellido }}
          </strong>?
        </p>

        <p>
          Esta persona dejará de aparecer en el listado de personal activo.
        </p>

        <!-- MENSAJE DE ERROR -->
        <p
          v-if="errorEliminacion"
          class="aviso aviso-error"
          role="alert"
        >
          {{ errorEliminacion }}
        </p>

        <!-- BOTONES -->
        <div class="acciones-formulario">
          <button
            type="button"
            class="boton boton-secundario"
            :disabled="eliminandoPersona"
            @click="emit('cerrar')"
          >
            Cancelar
          </button>

          <button
            type="button"
            class="boton boton-peligro"
            :disabled="eliminandoPersona"
            @click="emit('confirmar')"
          >
            {{ eliminandoPersona ? 'Eliminando...' : 'Sí, eliminar' }}
          </button>
        </div>
      </div>
    </div>
</template>

<style scoped>

.fondo-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: grid;
  place-items: center;
  overflow-y: auto;
  padding: 20px;
  background: color-mix(in srgb, var(--tinta) 55%, transparent);
}
.modal-personal {
  width: min(100%, 480px);
  max-height: 90vh;
  overflow-y: auto;
  padding: 26px;
  background: var(--superficie);
  color: var(--texto);
  border: 1px solid var(--borde);
}
.modal-personal h2 { margin-bottom: 20px; color: var(--texto); }
.formulario-personal { display: flex; flex-direction: column; gap: 16px; }
.campo-formulario { display: flex; flex-direction: column; gap: 6px; }
.campo-formulario label { font-weight: 650; color: var(--texto); }
.campo-formulario input,
.campo-formulario select {
  width: 100%;
  min-height: 44px;
  padding: 10px 12px;
  border: 1px solid var(--borde);
  border-radius: var(--radio-chico);
  color: var(--texto);
  background: var(--superficie);
  font: inherit;
}
.campo-formulario input:focus-visible,
.campo-formulario select:focus-visible {
  outline: none;
  border-color: var(--datos);
  box-shadow: var(--foco);
}
.acciones-formulario { display: flex; justify-content: flex-end; flex-wrap: wrap; gap: 10px; margin-top: 10px; }
@media (max-width: 500px) { .modal-personal { padding: 18px; } }

.modal-personal > p { color: var(--texto-suave); }
.modal-personal > p strong { color: var(--texto); }
</style>