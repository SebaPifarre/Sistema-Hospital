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
            class="boton boton-eliminar"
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
  padding: 20px;
  background: rgba(13, 42, 71, 0.55);
}

.modal-personal {
  width: min(100%, 480px);
  padding: 26px;
}

.modal-personal h2 {
  margin-bottom: 20px;
}

.acciones-formulario {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  margin-top: 10px;
}

.boton-eliminar {
  background-color: #dc3545;
  color: white;
  border: none;
  transition: background-color 0.2s ease;
}

.boton-eliminar:hover:not(:disabled) {
  background-color: #b02a37;
}

.boton-eliminar:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>