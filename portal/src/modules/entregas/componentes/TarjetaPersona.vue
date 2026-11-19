<script setup>
/**
 * Tarjeta de una persona con sus cuatro comidas del día.
 *
 * Muestra el nombre y el DNI en grande (es lo que se tiene que poder leer a un brazo
 * de distancia) y, por cada comida, su estado y el menú autorizado. No muestra más
 * datos personales que los necesarios para identificar a la persona. El estado va
 * siempre con marca y texto, además del color.
 */
import { computed } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { ESTADOS, estadoDeComida } from '../estados'

const props = defineProps({
  /** persona agrupada (ver agruparPorPersona). */
  persona: { type: Object, required: true },
  /** lista de COMIDAS con su idApi (el id del tipo de comida en la API). */
  comidas: { type: Array, required: true },
  /** id de la comida elegida, que se resalta. */
  elegida: { type: String, default: '' },
})

const filas = computed(() =>
  props.comidas.map((comida) => ({
    ...comida,
    estado: ESTADOS[estadoDeComida(props.persona, comida.idApi)],
    menu: props.persona.comidas[comida.idApi]?.menu?.nombre ?? null,
  })),
)

/**
 * Clase de color de la etiqueta del menú (el general es neutro).
 *
 * @param {string} menu - nombre del menú.
 * @returns {string} la clase CSS.
 */
function claseMenu(menu) {
  const nombre = menu.toLowerCase()
  if (nombre.startsWith('veget')) return 'menu-vegetariano'
  if (nombre.startsWith('cel')) return 'menu-celiaco'
  return 'menu-general'
}
</script>

<template>
  <article class="tarjeta persona">
    <header class="cabecera">
      <h2 class="nombre">{{ persona.apellido }}, {{ persona.nombre }}</h2>
      <p class="dni">DNI {{ persona.dni }}</p>
    </header>
    <ul class="comidas">
      <li
        v-for="fila in filas"
        :key="fila.id"
        class="fila"
        :class="{ elegida: fila.id === elegida }"
        :aria-current="fila.id === elegida ? 'true' : undefined"
      >
        <span class="comida" :class="`comida-${fila.id}`">
          <IconoLinea :nombre="fila.icono" :tamano="26" />
          {{ fila.nombre }}
        </span>
        <span v-if="fila.menu" class="menu" :class="claseMenu(fila.menu)">{{ fila.menu }}</span>
        <span class="estado" :class="fila.estado.clase">
          <span aria-hidden="true">{{ fila.estado.marca }}</span>
          {{ fila.estado.texto }}
        </span>
      </li>
    </ul>
  </article>
</template>

<style scoped>
.persona {
  padding: 20px;
}

.cabecera {
  margin-bottom: 14px;
}

.nombre {
  margin: 0;
  font-size: 1.9rem;
  line-height: 1.15;
}

.dni {
  margin: 4px 0 0;
  font-size: 1.35rem;
  font-weight: 650;
  color: var(--texto-suave);
}

.comidas {
  display: grid;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.fila {
  display: grid;
  grid-template-columns: minmax(130px, 1fr) auto auto;
  align-items: center;
  gap: 10px;
  min-height: 56px;
  padding: 8px 12px;
  background: var(--superficie-suave);
  border: 2px solid transparent;
  border-radius: var(--radio-chico);
}

.fila.elegida {
  background: var(--superficie);
  border-color: var(--activo);
}

.comida {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 1.15rem;
  font-weight: 650;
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

.menu,
.estado {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  font-size: 0.95rem;
  font-weight: 650;
  border-radius: 999px;
}

.menu-general {
  color: var(--texto-suave);
  background: var(--hundido);
}
.menu-vegetariano {
  color: var(--vegetariano);
  background: var(--vegetariano-fondo);
}
.menu-celiaco {
  color: var(--celiaco);
  background: var(--celiaco-fondo);
}

.estado-pendiente {
  color: var(--revisar);
  background: var(--revisar-fondo);
}
.estado-entregada {
  color: var(--autorizado);
  background: var(--autorizado-fondo);
}
.estado-no-autorizada {
  color: var(--texto-suave);
  background: var(--hundido);
}

@media (width <= 600px) {
  .fila {
    grid-template-columns: 1fr;
  }
}
</style>
