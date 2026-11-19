<script setup>
/**
 * «¿Quién retira?»: el responsable del retiro.
 *
 * Puede ser una de las personas que reciben la comida o alguien más («Otra persona»),
 * identificado con DNI, nombre y apellido, como pide la API. Con dos o más personas es
 * obligatorio; la pantalla deja uno elegido por defecto para que se vea y se pueda cambiar.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'
import CampoFormulario from '@/componentes/CampoFormulario.vue'
import { DNI_MAXIMO } from '../validaciones'

defineProps({
  /** personas que reciben la comida: [{ id, nombre, apellido }]. */
  opciones: { type: Array, required: true },
  /** errores de los campos del tercero: { dni, nombre, apellido }. */
  errores: { type: Object, default: () => ({}) },
  deshabilitado: { type: Boolean, default: false },
})

/** Elección: { tipo: 'persona', id } o { tipo: 'tercero' }. */
const eleccion = defineModel('eleccion', { type: Object, required: true })
/** Datos de quien retira cuando no es una de las personas: { dni, nombre, apellido }. */
const tercero = defineModel('tercero', { type: Object, required: true })

function elegirPersona(id) {
  eleccion.value = { tipo: 'persona', id }
}

function elegirTercero() {
  eleccion.value = { tipo: 'tercero' }
}

/** Deja solo dígitos en el DNI del tercero. */
function soloDigitos(evento) {
  // se modifica el mismo objeto (no se reemplaza), igual que lo hacen los v-model de nombre y apellido
  tercero.value.dni = evento.target.value.replace(/\D/g, '').slice(0, DNI_MAXIMO)
}
</script>

<template>
  <section class="quien" aria-labelledby="quien-titulo">
    <h3 id="quien-titulo" class="titulo">¿Quién retira?</h3>
    <div class="opciones" role="group" aria-labelledby="quien-titulo">
      <button
        v-for="persona in opciones"
        :key="persona.id"
        type="button"
        class="opcion"
        :aria-pressed="eleccion.tipo === 'persona' && eleccion.id === persona.id"
        :disabled="deshabilitado"
        @click="elegirPersona(persona.id)"
      >
        {{ persona.nombre }} {{ persona.apellido }}
      </button>
      <button
        type="button"
        class="opcion"
        :aria-pressed="eleccion.tipo === 'tercero'"
        :disabled="deshabilitado"
        @click="elegirTercero"
      >
        <IconoLinea nombre="usuario-mas" :tamano="20" />
        Otra persona
      </button>
    </div>

    <div v-if="eleccion.tipo === 'tercero'" class="tercero">
      <CampoFormulario
        id="tercero-dni"
        etiqueta="DNI de quien retira"
        :error="errores.dni"
        v-slot="{ aria }"
      >
        <input
          id="tercero-dni"
          v-bind="aria"
          :value="tercero.dni"
          inputmode="numeric"
          autocomplete="off"
          :maxlength="DNI_MAXIMO"
          :disabled="deshabilitado"
          @input="soloDigitos"
        />
      </CampoFormulario>
      <CampoFormulario
        id="tercero-nombre"
        etiqueta="Nombre"
        :error="errores.nombre"
        v-slot="{ aria }"
      >
        <input
          id="tercero-nombre"
          v-bind="aria"
          v-model="tercero.nombre"
          autocomplete="off"
          :disabled="deshabilitado"
        />
      </CampoFormulario>
      <CampoFormulario
        id="tercero-apellido"
        etiqueta="Apellido"
        :error="errores.apellido"
        v-slot="{ aria }"
      >
        <input
          id="tercero-apellido"
          v-bind="aria"
          v-model="tercero.apellido"
          autocomplete="off"
          :disabled="deshabilitado"
        />
      </CampoFormulario>
    </div>
  </section>
</template>

<style scoped>
.quien {
  display: grid;
  gap: 12px;
  padding: 16px;
  background: var(--superficie-suave);
  border: 1px solid var(--borde);
  border-radius: 16px;
}

.titulo {
  font-size: 17px;
  font-stretch: 115%;
  font-weight: 720;
}

.opciones {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.opcion {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  min-height: 48px;
  padding: 0 16px;
  font: inherit;
  font-size: 15px;
  font-weight: 620;
  color: var(--texto);
  cursor: pointer;
  touch-action: manipulation;
  background: var(--superficie);
  border: 1.5px solid var(--borde-fuerte);
  border-radius: 12px;
}

.opcion[aria-pressed='true'] {
  color: var(--sobre-activo);
  background: var(--activo);
  border-color: var(--activo);
}

.opcion:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.opcion:disabled {
  opacity: 0.45;
  cursor: default;
}

.tercero {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
}
</style>
