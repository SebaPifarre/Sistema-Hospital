<script setup>
defineProps({
  personaEditando: { type: Object, default: null },
  cargandoEdicion: { type: Boolean, required: true },
  guardandoEdicion: { type: Boolean, required: true },
  errorEdicion: { type: String, required: true },
  formulario: { type: Object, required: true },
  menus: { type: Array, required: true }
})
const emit = defineEmits(['guardar', 'cerrar', 'cancelar', 'cerrar-fondo'])
</script>

<template>
<div
      
      class="fondo-modal"
      @click.self="emit('cerrar-fondo')"
    >
      <div
        class="modal-personal tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-edicion"
      >
        <h2 id="titulo-edicion">Editar personal</h2>

        <p v-if="cargandoEdicion">
          Cargando información...
        </p>

        <div v-else-if="errorEdicion" class="estado-error-modal">
          <p class="aviso aviso-error" role="alert">
            {{ errorEdicion }}
          </p>

          <button
            type="button"
            class="boton boton-secundario"
            @click="emit('cerrar')"
          >
            Cerrar
          </button>
        </div>

        <form
          v-else-if="personaEditando"
          class="formulario-personal"
          @submit.prevent="emit('guardar')"
        >
          <div class="campo-formulario">
            <label for="nombre">Nombre</label>
            <input
              id="nombre"
              v-model="formulario.nombre"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="apellido">Apellido</label>
            <input
              id="apellido"
              v-model="formulario.apellido"
              type="text"
              maxlength="100"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="dni">DNI</label>
            <input
              id="dni"
              v-model="formulario.dni"
              type="text"
              inputmode="numeric"
              pattern="[0-9]{7,8}"
              maxlength="8"
              minlength="7"
              required
            />
          </div>

          <div class="campo-formulario">
            <label for="menu">Tipo de menú</label>
            <select
              id="menu"
              v-model="formulario.menu_id"
              required
            >
              <option value="" disabled>
                Seleccioná un menú
              </option>

              <option
                v-for="menu in menus"
                :key="menu.id"
                :value="menu.id"
              >
                {{ menu.nombre }}
              </option>
            </select>
          </div>

          <div class="acciones-formulario">
            <button
              type="button"
              class="boton boton-secundario"
              :disabled="guardandoEdicion"
              @click="emit('cancelar')"
            >
              Cancelar
            </button>

            <button
              type="submit"
              class="boton boton-primario"
              :disabled="guardandoEdicion"
            >
              {{ guardandoEdicion ? 'Guardando...' : 'Guardar cambios' }}
            </button>
          </div>
        </form>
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
</style>