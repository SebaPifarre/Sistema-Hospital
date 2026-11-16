<script setup>
defineProps({ busqueda: { type: String, required: true } })
const emit = defineEmits(['actualizar-busqueda'])
</script>

<template>
<div class="buscador-personal">
      <label for="buscar-personal">Buscar personal</label>

      <div class="campo-busqueda">
        <input
          id="buscar-personal"
          :value="busqueda"
          @input="emit('actualizar-busqueda', $event.target.value)"
          type="search"
          placeholder="Nombre, apellido o DNI..."
          autocomplete="off"
        />

        <button
          v-if="busqueda"
          type="button"
          class="boton-limpiar"
          aria-label="Limpiar búsqueda"
          @click="emit('actualizar-busqueda', '')"
        >
          Limpiar
        </button>
      </div>
    </div>
</template>

<style scoped>
.buscador-personal {
  margin-bottom: 20px;
}

.buscador-personal label {
  display: block;
  margin-bottom: 8px;
  font-weight: 650;
}

.campo-busqueda {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border: 1px solid var(--borde);
  border-radius: 12px;
  background: white;
}

.campo-busqueda input {
  flex: 1;
  min-width: 0;
  padding: 8px;
  border: none;
  outline: none;
  background: transparent;
  font: inherit;
}

.boton-limpiar {
  padding: 6px 10px;
  border: none;
  border-radius: 8px;
  background: var(--revisar-fondo);
  color: var(--marino);
  cursor: pointer;
  font: inherit;
}
</style>