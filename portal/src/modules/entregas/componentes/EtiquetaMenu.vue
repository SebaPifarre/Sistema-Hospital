<script setup>
/**
 * Etiqueta del menú de una persona: ícono más la palabra (nunca solo el color).
 *
 * General en neutro, vegetariano en verde con la hoja y celíaco en violeta con la espiga
 * tachada y el texto «sin TACC». La versión "fuerte" va con fondo, para la ficha del kiosco.
 */
import { computed } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'

const props = defineProps({
  /** nombre del menú, tal como lo devuelve la API ("General", "Vegetariano", "Celiaco"). */
  menu: { type: String, required: true },
  /** versión destacada, con fondo y más alta. */
  fuerte: { type: Boolean, default: false },
})

const tipo = computed(() => {
  const nombre = props.menu.toLowerCase()
  if (nombre.startsWith('veget')) return 'vegetariano'
  if (nombre.startsWith('cel')) return 'celiaco'
  return 'general'
})
const icono = computed(
  () => ({ vegetariano: 'hoja', celiaco: 'sin-tacc', general: 'almuerzo' })[tipo.value],
)
const texto = computed(() => (tipo.value === 'celiaco' ? 'Celíaco · sin TACC' : props.menu))
</script>

<template>
  <span class="etiqueta-menu" :class="[`menu-${tipo}`, { fuerte }]">
    <IconoLinea :nombre="icono" :tamano="16" />
    {{ texto }}
  </span>
</template>

<style scoped>
.etiqueta-menu {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 13.5px;
  font-weight: 560;
  color: var(--texto-suave);
  white-space: nowrap;
}

.etiqueta-menu :deep(svg) {
  flex: none;
  color: var(--texto-tenue);
}

.menu-vegetariano,
.menu-vegetariano :deep(svg) {
  color: var(--vegetariano);
}

.menu-celiaco,
.menu-celiaco :deep(svg) {
  color: var(--celiaco);
}

.menu-celiaco {
  font-weight: 650;
}

.fuerte {
  min-height: 30px;
  padding: 0 11px;
  font-size: 14.5px;
  background: var(--hundido);
  border-radius: 8px;
}

.fuerte.menu-vegetariano {
  background: var(--vegetariano-fondo);
}

.fuerte.menu-celiaco {
  background: var(--celiaco-fondo);
}
</style>
