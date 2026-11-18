<script setup>
/**
 * Un campo de formulario: etiqueta, control y mensaje de error debajo.
 *
 * El input (o select, textarea...) va en el slot, con el mismo id que el campo.
 * El slot recibe "aria", con los atributos que conectan el input con su error para
 * los lectores de pantalla; se pasan con v-bind:
 *
 *   <CampoFormulario id="dni" etiqueta="DNI" :error="errores.dni" v-slot="{ aria }">
 *     <input id="dni" v-model="valores.dni" v-bind="aria" />
 *   </CampoFormulario>
 */
import { computed } from 'vue'

const props = defineProps({
  /** id del input, que tiene que ser el nombre del campo (lo usa useFormulario para el foco). */
  id: { type: String, required: true },
  /** texto de la etiqueta. */
  etiqueta: { type: String, required: true },
  /** mensaje de error del campo; sin error, no se muestra nada. */
  error: { type: String, default: '' },
})

const idError = computed(() => `${props.id}-error`)

const aria = computed(() => ({
  'aria-invalid': props.error ? 'true' : 'false',
  'aria-describedby': props.error ? idError.value : undefined,
}))
</script>

<template>
  <div class="campo">
    <label :for="id">{{ etiqueta }}</label>
    <div class="control" :class="{ invalido: error }">
      <slot :aria="aria" />
    </div>
    <p v-if="error" :id="idError" class="error-campo">{{ error }}</p>
  </div>
</template>
