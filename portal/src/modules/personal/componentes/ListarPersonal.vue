<script setup>
import ItemPersonal from './ItemPersonal.vue'
defineProps({
  personal: { type: Array, required: true },
  nombreMenu: { type: Function, required: true }
})
const emit = defineEmits(['ver', 'editar', 'eliminar'])
</script>

<template>
<div class="listado-personal" aria-label="Personal fijo activo">
  <ItemPersonal
    v-for="persona in personal"
    :key="persona.id"
    :persona="persona"
    :nombre-menu="nombreMenu"
    @ver="emit('ver', $event)"
    @editar="emit('editar', $event)"
    @eliminar="emit('eliminar', $event)"
  />
</div>
<p v-if="personal.length" class="total-personal">
  {{ personal.length }} {{ personal.length === 1 ? 'persona activa' : 'personas activas' }}
</p>
</template>

<style scoped>
.total-personal { color: var(--texto-suave); }

.listado-personal {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 420px), 1fr));
  gap: 12px;
}

.total-personal {
  margin: 14px 2px 0;
  color: var(--texto-suave);
  font-size: 0.88rem;
}

@media (max-width: 767px) {
  .listado-personal {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>