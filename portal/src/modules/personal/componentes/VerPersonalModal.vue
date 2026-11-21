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

.detalle-personal { display: flex; flex-direction: column; gap: 12px; margin-bottom: 24px; }
.detalle-personal p { margin: 0; }
</style>