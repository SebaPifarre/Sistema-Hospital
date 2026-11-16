<script setup>
defineProps({
  persona: { type: Object, required: true },
  nombreMenu: { type: Function, required: true }
})
const emit = defineEmits(['ver', 'editar', 'eliminar'])
</script>

<template>
<article v-for="persona in personal" :key="persona.id" class="tarjeta fila-personal">

        <!-- Info personal -->
         <div class="informacion-personal">

            <div class="avatar-personal" aria-hidden="true">
              {{ persona.nombre?.charAt(0) }}{{ persona.apellido?.charAt(0) }}
            </div>
            <div class="datos-personal">
              <h2>{{ persona.nombre }} {{ persona.apellido }}</h2>
              <p>{{ nombreMenu(persona) }}</p>
          </div>
        </div>

        <!-- Botones junto a persona -->
         <div class="acciones-personal">

            <button
                type="button"
                class="boton boton-secundario"
                @click="emit('ver', persona.id)"
            >
                Ver
            </button>
            <button
                type="button"
                class="boton boton-secundario"
                @click="emit('editar', persona.id)"
            >
                Editar
            </button>
            <button
              type="button"
              class="boton boton-eliminar"
              @click="emit('eliminar', persona)"
            >
              Eliminar
            </button>
         </div>

      
      </article>
</template>

<style scoped>
.fila-personal {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  min-width: 0;
  padding: 16px 18px;
}

.informacion-personal { /* Mantiene el avatar y los datos juntos*/
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}

.acciones-personal {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  flex-shrink: 0;
}

.avatar-personal {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  color: var(--marino);
  background: var(--revisar-fondo);
  font-weight: 750;
  text-transform: uppercase;
}

.datos-personal {
  min-width: 0;
}

.datos-personal h2 {
  overflow-wrap: normal; /* Ahora el naveador va a tratar de mantener las palabras completas (sin partirlas en cualquier carácter)*/
  word-break: normal;
  font-size: 1rem;
  margin: 0;
}

.datos-personal p,
.texto-suave {
  margin: 4px 0 0;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

/* Botones de eliminación */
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