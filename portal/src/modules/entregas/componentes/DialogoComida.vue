<script setup>
/**
 * «¿Qué comida estás entregando?»: cambiar la comida a mano.
 *
 * La pantalla elige sola la comida según la hora; si el turno se adelantó o se atrasó se
 * cambia acá. Cada opción lleva su ícono con el color de la comida, su nombre y su horario.
 * «Volver a la automática» aparece cuando hay una elegida a mano.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'
import { useKioscoStore } from '../useKiosco'
import DialogoKiosko from './DialogoKiosko.vue'

defineEmits(['cerrar'])

const kiosco = useKioscoStore()
</script>

<template>
  <DialogoKiosko
    titulo="¿Qué comida estás entregando?"
    descripcion="La pantalla elige sola según la hora. Cambiala si el turno se adelantó o se atrasó."
    icono="reloj"
    @cerrar="$emit('cerrar')"
  >
    <div class="opciones" role="group" aria-label="Comida a entregar">
      <button
        v-for="comida in kiosco.comidas"
        :key="comida.id"
        type="button"
        class="opcion"
        :class="`comida-${comida.id}`"
        :aria-pressed="kiosco.comidaId === comida.id"
        @click="kiosco.elegirComida(comida.id)"
      >
        <IconoLinea :nombre="comida.icono" :tamano="30" />
        <span class="nombre">{{ comida.nombre }}</span>
        <span class="horario numeros">{{ comida.desde }} a {{ comida.hasta }}</span>
        <span v-if="kiosco.enCurso === comida.id" class="ahora">Por horario</span>
      </button>
    </div>
    <template #pie>
      <button
        v-if="kiosco.esManual"
        type="button"
        class="boton boton-secundario grande"
        @click="kiosco.volverALaAutomatica()"
      >
        Volver a la automática
      </button>
      <button
        type="button"
        class="boton boton-primario grande"
        data-foco-inicial
        @click="$emit('cerrar')"
      >
        Listo
      </button>
    </template>
  </DialogoKiosko>
</template>

<style scoped>
.opciones {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.opcion {
  position: relative;
  display: grid;
  gap: 4px;
  align-content: center;
  justify-items: start;
  min-height: 110px;
  padding: 14px 18px;
  font: inherit;
  color: var(--texto);
  text-align: left;
  cursor: pointer;
  touch-action: manipulation;
  background: var(--superficie);
  border: 2px solid var(--borde);
  border-radius: 18px;
}

.comida-desayuno :deep(svg) {
  color: var(--desayuno);
}
.comida-almuerzo :deep(svg) {
  color: var(--almuerzo);
}
.comida-merienda :deep(svg) {
  color: var(--merienda);
}
.comida-cena :deep(svg) {
  color: var(--cena);
}

.opcion[aria-pressed='true'] {
  background: var(--celeste-fondo);
  border-color: var(--activo);
}

.opcion:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.nombre {
  font-size: 20px;
  font-weight: 720;
}

.horario {
  font-size: 14px;
  color: var(--texto-suave);
}

.ahora {
  position: absolute;
  top: 10px;
  right: 12px;
  font-size: 12px;
  font-weight: 650;
  color: var(--texto-tenue);
}

.grande {
  min-height: 52px;
  touch-action: manipulation;
}
</style>
