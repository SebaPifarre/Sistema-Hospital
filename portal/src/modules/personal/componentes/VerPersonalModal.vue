<script setup>
defineProps({
  personaSeleccionada: { type: Object, default: null },
  cargandoDetalle: { type: Boolean, required: true },
  errorDetalle: { type: String, required: true },
  nombreMenu: { type: Function, required: true }
})
const emit = defineEmits(['cerrar'])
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
            aria-labelledby="titulo-modal"
        >
            <h2 id="titulo-modal">Información del personal</h2>

            <p v-if="cargandoDetalle">Cargando información...</p>

            <p v-else-if="errorDetalle" class="aviso aviso-error">
                {{ errorDetalle }}
            </p>

            <div v-else-if="personaSeleccionada" class="detalle-personal">
                <p>
                    <strong>Nombre:</strong>
                    {{ personaSeleccionada.nombre }}
                </p>

                <p>
                    <strong>Apellido:</strong>
                    {{ personaSeleccionada.apellido }}
                </p>

                <p>
                    <strong>DNI:</strong>
                    {{ personaSeleccionada.dni }}
                </p>

                <p>
                    <strong>Tipo de menú:</strong>
                    {{ nombreMenu(personaSeleccionada) }}
                </p>

                <p>
                    <strong>Estado:</strong>
                    {{ personaSeleccionada.estado }}
                </p>

                <p>
                    <strong>Sector:</strong>
                    {{ personaSeleccionada.sector?.nombre ?? 'Sin sector' }}
                </p>
            </div>

            <button
                type="button"
                class="boton boton-secundario"
                @click="emit('cerrar')"
            >
                Cerrar
            </button>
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

.detalle-personal {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 24px;
}

.detalle-personal p {
  margin: 0;
}
</style>