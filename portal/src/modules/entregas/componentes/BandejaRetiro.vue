<script setup>
/**
 * Columna derecha del kiosco: el retiro en curso.
 *
 * Arriba, el título con la cantidad de personas y «Empezar de nuevo». En el medio (con
 * scroll), la ficha de cada persona y, si corresponde, «¿Quién retira?». Abajo, el pie
 * con quién retira, la barra de tiempo hasta que la pantalla se limpie sola y el botón
 * principal, que dice exactamente qué se entrega («Revisar y entregar 2 almuerzos»).
 */
import { computed, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { comidaConCantidad } from '@/utils/comidas'
import { useKioscoStore } from '../useKiosco'
import FichaPersona from './FichaPersona.vue'
import QuienRetira from './QuienRetira.vue'

const props = defineProps({
  /** personas del retiro (con sus comidas). */
  personas: { type: Array, required: true },
  /** ids de las personas que el usuario sacó de este retiro (no se les entrega). */
  excluidos: { type: Array, default: () => [] },
  /** personas a las que se les va a entregar la comida en curso. */
  elegibles: { type: Array, required: true },
  /** errores generales que devolvió la API al intentar entregar (los que no son de una persona). */
  errores: { type: Array, default: () => [] },
  /** errores de la API que corresponden a una persona: { [person_id]: mensaje }. */
  erroresPersona: { type: Object, default: () => ({}) },
  /** errores de los campos del tercero. */
  erroresTercero: { type: Object, default: () => ({}) },
  /** nombre de quien retira, para el pie. */
  nombreResponsable: { type: String, default: '' },
  /** tiempo que queda antes de limpiar la pantalla, de 1 a 0. */
  restante: { type: Number, default: 1 },
  /** segundos totales de la cuenta regresiva (para el texto). */
  segundos: { type: Number, default: 60 },
  /** sin conexión o enviando. */
  deshabilitado: { type: Boolean, default: false },
})

const emit = defineEmits(['quitar', 'alternar', 'vaciar', 'entregar'])

const eleccion = defineModel('eleccion', { type: Object, required: true })
const tercero = defineModel('tercero', { type: Object, required: true })

const kiosco = useKioscoStore()
const cambiando = ref(false)
const bloque = ref(null)

const comida = computed(() => kiosco.comida)
const hayErrores = computed(
  () => props.errores.length > 0 || Object.keys(props.erroresPersona).length > 0,
)
const mostrarQuien = computed(() => props.elegibles.length > 1 || cambiando.value)
const textoBoton = computed(() =>
  props.elegibles.length === 0
    ? 'Elegí a quién entregar'
    : `Revisar y entregar ${props.elegibles.length} ${comidaConCantidad(comida.value.nombre, props.elegibles.length)}`,
)
const segundosRestantes = computed(() => Math.ceil(props.restante * props.segundos))

function cambiarResponsable() {
  cambiando.value = true
  // espera a que el bloque se dibuje y lo lleva a la vista
  requestAnimationFrame(() => bloque.value?.scrollIntoView({ behavior: 'smooth', block: 'center' }))
}
</script>

<template>
  <section class="bandeja" aria-labelledby="bandeja-titulo">
    <header class="cabecera">
      <h2 id="bandeja-titulo" class="titulo">Retiro en curso</h2>
      <span v-if="personas.length" class="cuenta numeros">
        {{ personas.length }} {{ personas.length === 1 ? 'persona' : 'personas' }}
      </span>
      <button
        v-if="personas.length"
        type="button"
        class="boton boton-secundario vaciar"
        :disabled="deshabilitado"
        @click="emit('vaciar')"
      >
        <IconoLinea nombre="cerrar" :tamano="18" />
        Empezar de nuevo
      </button>
    </header>

    <div class="cuerpo">
      <div v-if="hayErrores" class="alerta" role="alert">
        <IconoLinea nombre="alerta" :tamano="22" />
        <div>
          <strong>No se pudo registrar la entrega</strong>
          <ul v-if="errores.length">
            <li v-for="(texto, i) in errores" :key="i">{{ texto }}</li>
          </ul>
          <p class="alerta-ayuda">
            No se registró nada. Revisá lo marcado en el retiro y volvé a intentar.
          </p>
        </div>
      </div>

      <div v-if="personas.length === 0" class="vacia">
        <span class="plato" aria-hidden="true"><IconoLinea nombre="almuerzo" :tamano="64" /></span>
        <h3 class="vacia-titulo">Buscá a la primera persona</h3>
        <p class="vacia-texto">
          Por DNI, nombre o sector. Si alguien retira para otros, sumalos al mismo retiro y elegí
          quién se lleva las bandejas.
        </p>
      </div>

      <template v-else>
        <FichaPersona
          v-for="persona in personas"
          :key="persona.id"
          :persona="persona"
          :comidas="kiosco.comidas"
          :comida-id="kiosco.comidaId"
          :incluida="!excluidos.includes(persona.id)"
          :error="erroresPersona[persona.id]"
          :sector="kiosco.nombreDeSector(persona.sector_id)"
          :deshabilitado="deshabilitado"
          @quitar="emit('quitar', persona.id)"
          @alternar="emit('alternar', persona.id)"
        />
        <div v-if="mostrarQuien && elegibles.length" ref="bloque">
          <QuienRetira
            v-model:eleccion="eleccion"
            v-model:tercero="tercero"
            :opciones="elegibles"
            :errores="erroresTercero"
            :deshabilitado="deshabilitado"
          />
        </div>
      </template>
    </div>

    <footer class="pie">
      <p v-if="elegibles.length" class="retira">
        <IconoLinea nombre="perfil" :tamano="18" />
        <span
          >Retira <strong>{{ nombreResponsable || 'a elegir' }}</strong></span
        >
        <button
          type="button"
          class="boton-enlace"
          :disabled="deshabilitado"
          @click="cambiarResponsable"
        >
          Cambiar
        </button>
      </p>
      <p v-if="personas.length" class="inactividad-texto">
        <IconoLinea nombre="reloj" :tamano="16" />
        Se limpia sola en <span class="numeros">{{ segundosRestantes }}</span> s sin uso
        <span class="barra" aria-hidden="true">
          <span class="barra-relleno" :style="{ transform: `scaleX(${restante})` }" />
        </span>
      </p>
      <button
        type="button"
        class="boton boton-primario entregar"
        :disabled="deshabilitado || elegibles.length === 0"
        @click="emit('entregar')"
      >
        <IconoLinea nombre="caja" :tamano="22" />
        {{ textoBoton }}
      </button>
    </footer>
  </section>
</template>

<style scoped>
.bandeja {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr) auto;
  min-height: 0;
  background: var(--superficie);
  border-radius: 24px;
  box-shadow: var(--sombra);
  overflow: hidden;
}

.cabecera {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  padding: 18px 22px 12px;
}

.titulo {
  font-size: 20px;
  font-stretch: 118%;
  font-weight: 740;
}

.cuenta {
  padding: 2px 10px;
  font-size: 13px;
  font-weight: 660;
  color: var(--datos);
  background: var(--celeste-fondo);
  border-radius: 999px;
}

.vaciar {
  min-height: 48px;
  margin-left: auto;
  touch-action: manipulation;
}

.cuerpo {
  display: grid;
  gap: 12px;
  align-content: start;
  min-height: 0;
  padding: 4px 22px 16px;
  overflow-y: auto;
}

.alerta {
  display: flex;
  gap: 12px;
  padding: 14px 16px;
  color: var(--rechazado);
  background: var(--rechazado-fondo);
  border-radius: 12px;
}

.alerta :deep(svg) {
  flex: none;
}

.alerta ul {
  margin: 6px 0 0;
  padding-left: 18px;
  color: var(--texto);
}

.alerta-ayuda {
  margin: 8px 0 0;
  font-size: 13.5px;
  color: var(--texto-suave);
}

.vacia {
  display: grid;
  gap: 10px;
  justify-items: center;
  padding: 40px 16px;
  text-align: center;
}

.plato {
  display: grid;
  width: 150px;
  height: 150px;
  color: var(--datos);
  background: var(--celeste-fondo);
  border-radius: 50%;
  place-items: center;
}

.vacia-titulo {
  font-size: 17px;
  font-stretch: 115%;
  font-weight: 720;
}

.vacia-texto {
  max-width: 46ch;
  margin: 0;
  color: var(--texto-suave);
}

.pie {
  display: grid;
  gap: 10px;
  padding: 14px 22px calc(18px + env(safe-area-inset-bottom));
  background: var(--superficie-suave);
  border-top: 1px solid var(--borde);
}

.retira {
  display: flex;
  gap: 8px;
  align-items: center;
  margin: 0;
  font-size: 15px;
  color: var(--texto-suave);
}

.boton-enlace {
  min-height: 48px;
  padding: 0 8px;
  font: inherit;
  font-weight: 650;
  color: var(--datos);
  cursor: pointer;
  touch-action: manipulation;
  background: none;
  border: 0;
}

.boton-enlace:hover:not(:disabled) {
  text-decoration: underline;
}

.boton-enlace:focus-visible {
  outline: none;
  box-shadow: var(--foco);
  border-radius: 8px;
}

.inactividad-texto {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin: 0;
  font-size: 13px;
  color: var(--texto-tenue);
}

.barra {
  flex: 1 1 120px;
  height: 4px;
  overflow: hidden;
  background: var(--hundido);
  border-radius: 4px;
}

.barra-relleno {
  display: block;
  height: 100%;
  background: var(--texto-tenue);
  transform-origin: left;
}

.entregar {
  min-height: 64px;
  font-size: 19px;
  border-radius: 14px;
  touch-action: manipulation;
}
</style>
