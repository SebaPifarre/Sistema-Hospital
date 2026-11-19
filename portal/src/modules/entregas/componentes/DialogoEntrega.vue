<script setup>
/**
 * Resumen antes de confirmar la entrega.
 *
 * Confirmación obligatoria para una operación que no se deshace: muestra las personas, la
 * comida, el menú de cada bandeja, los totales por menú y quién retira. El botón se
 * deshabilita mientras se registra, para que no haya envíos duplicados.
 */
import { computed } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { comidaConCantidad } from '@/utils/comidas'
import { formatoDni, iniciales } from '@/utils/formatos'
import DialogoKiosko from './DialogoKiosko.vue'
import EtiquetaMenu from './EtiquetaMenu.vue'

const props = defineProps({
  /** personas a las que se entrega, con sus comidas. */
  personas: { type: Array, required: true },
  /** la comida en curso (con idApi). */
  comida: { type: Object, required: true },
  /** nombre de quien retira. */
  responsable: { type: String, required: true },
  /** true mientras se registra la entrega. */
  enviando: { type: Boolean, default: false },
})

defineEmits(['cerrar', 'confirmar'])

const filas = computed(() =>
  props.personas.map((persona) => ({
    persona,
    menu: persona.comidas[props.comida.idApi]?.menu?.nombre ?? '',
  })),
)

// bandejas por menú: [{ menu, cantidad }]
const totales = computed(() => {
  const cuenta = new Map()
  for (const fila of filas.value) cuenta.set(fila.menu, (cuenta.get(fila.menu) ?? 0) + 1)
  return [...cuenta].map(([menu, cantidad]) => ({ menu, cantidad }))
})

const titulo = computed(
  () =>
    `Entregar ${props.personas.length} ${comidaConCantidad(props.comida.nombre, props.personas.length)}`,
)
</script>

<template>
  <DialogoKiosko
    :titulo="titulo"
    descripcion="Revisá las bandejas antes de confirmar. Esta operación no se puede deshacer."
    icono="caja"
    ancho
    @cerrar="!enviando && $emit('cerrar')"
  >
    <ul class="filas" aria-label="Personas del retiro">
      <li v-for="fila in filas" :key="fila.persona.id" class="fila">
        <span class="avatar numeros" aria-hidden="true">{{ iniciales(fila.persona) }}</span>
        <span class="persona">
          <strong>{{ fila.persona.nombre }} {{ fila.persona.apellido }}</strong>
          <span class="dni numeros">DNI {{ formatoDni(fila.persona.dni) }}</span>
        </span>
        <span class="comida" :class="`comida-${comida.id}`">
          <IconoLinea :nombre="comida.icono" :tamano="18" />
          {{ comida.nombre }}
        </span>
        <EtiquetaMenu v-if="fila.menu" :menu="fila.menu" fuerte />
      </li>
    </ul>

    <p class="totales">
      Bandejas:
      <span v-for="total in totales" :key="total.menu" class="total">
        <strong class="numeros">{{ total.cantidad }}</strong>
        <EtiquetaMenu :menu="total.menu" />
      </span>
    </p>

    <p class="retira">
      <span class="avatar chico" aria-hidden="true"
        ><IconoLinea nombre="perfil" :tamano="20"
      /></span>
      <span>
        <span class="retira-etiqueta">Retira</span>
        <strong class="retira-nombre">{{ responsable }}</strong>
      </span>
    </p>

    <template #pie>
      <button
        type="button"
        class="boton boton-secundario grande"
        :disabled="enviando"
        @click="$emit('cerrar')"
      >
        Volver
      </button>
      <button
        type="button"
        class="boton boton-primario grande"
        data-foco-inicial
        :disabled="enviando"
        @click="$emit('confirmar')"
      >
        <span v-if="enviando" class="giro" aria-hidden="true" />
        <IconoLinea v-else nombre="check" :tamano="20" />
        {{ enviando ? 'Registrando…' : 'Confirmar entrega' }}
      </button>
    </template>
  </DialogoKiosko>
</template>

<style scoped>
.filas {
  display: grid;
  margin: 0;
  padding: 0;
  list-style: none;
  border: 1px solid var(--borde);
  border-radius: 16px;
}

.fila {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  min-height: 64px;
  padding: 10px 16px;
  border-top: 1px solid var(--borde);
}

.fila:first-child {
  border-top: 0;
}

.avatar {
  display: grid;
  flex: none;
  width: 38px;
  height: 38px;
  font-size: 13.5px;
  font-weight: 700;
  background: var(--celeste-fondo);
  border-radius: 50%;
  place-items: center;
}

.persona {
  display: grid;
  flex: 1 1 180px;
  min-width: 0;
  font-size: 16px;
}

.dni {
  font-size: 13px;
  color: var(--texto-suave);
}

.comida {
  display: inline-flex;
  gap: 6px;
  align-items: center;
  font-size: 14px;
  color: var(--texto-suave);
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

.totales {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  align-items: center;
  margin: 0;
  padding: 10px 16px;
  font-size: 14px;
  color: var(--texto-suave);
  background: var(--superficie-suave);
  border-radius: 12px;
}

.total {
  display: inline-flex;
  gap: 6px;
  align-items: center;
}

.retira {
  display: flex;
  gap: 12px;
  align-items: center;
  margin: 0;
}

.avatar.chico {
  background: var(--celeste-fondo);
}

.retira-etiqueta {
  display: block;
  font-size: 13px;
  color: var(--texto-suave);
}

.retira-nombre {
  font-size: 18px;
}

.grande {
  min-height: 52px;
  font-size: 16.5px;
  touch-action: manipulation;
}

.giro {
  width: 18px;
  height: 18px;
  border: 2.5px solid currentcolor;
  border-right-color: transparent;
  border-radius: 50%;
  animation: giro 0.7s linear infinite;
}

@keyframes giro {
  to {
    transform: rotate(360deg);
  }
}
</style>
