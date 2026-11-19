<script setup>
/**
 * Columna izquierda del kiosco: buscar a la persona por DNI, por nombre o por sector.
 *
 * - DNI: visor y teclado numérico propios; valida mientras se escribe (7 u 8 dígitos).
 * - Nombre: teclado de letras propio (con Ñ); muestra los resultados mientras se escribe.
 * - Sector: los sectores con comidas pendientes (de más a menos) y, al elegir uno, sus
 *   personas ya marcadas para sumarlas todas al retiro.
 *
 * Nunca abre el teclado del sistema de la tablet. También acepta un lector o un teclado
 * físico. No decide nada del retiro: avisa con "agregar" las personas elegidas.
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { formatoDni, iniciales } from '@/utils/formatos'
import { estadoDeComida } from '../estados'
import {
  personaPorDni,
  personasPorNombre,
  personasPorSector,
  sectoresConPendientes,
} from '../busquedas'
import { validarDni } from '../validaciones'
import { useKioscoStore } from '../useKiosco'
import VisorDni from './VisorDni.vue'
import TecladoNumerico from './TecladoNumerico.vue'
import TecladoLetras from './TecladoLetras.vue'
import EtiquetaMenu from './EtiquetaMenu.vue'

const props = defineProps({
  /** cuántas personas más entran en el retiro. */
  lugares: { type: Number, required: true },
  /** máximo de personas por entrega (para el mensaje). */
  maximo: { type: Number, required: true },
  /** ids de las personas que ya están en el retiro. */
  incluidos: { type: Array, default: () => [] },
  /** sin conexión o con un diálogo abierto: no se puede buscar. */
  bloqueado: { type: Boolean, default: false },
})

const emit = defineEmits(['agregar'])

const kiosco = useKioscoStore()

const MODOS = [
  { id: 'dni', nombre: 'DNI', icono: 'numeral' },
  { id: 'nombre', nombre: 'Nombre', icono: 'texto' },
  { id: 'sector', nombre: 'Sector', icono: 'sector' },
]
const MIN_LETRAS = 2
const ESPERA_ESCRITURA_MS = 350

const modo = ref('dni')
const buscando = ref(false)
const mensaje = ref('')
const hayError = ref(false)

// DNI
const dni = ref('')
const dniValido = computed(() => validarDni(dni.value) === null)

// nombre
const texto = ref('')
const resultados = ref([])
let esperaNombre = null
let pedidoNombre = 0

// sector
const sectores = ref([])
const sectorElegido = ref(null)
const personasSector = ref([])
const marcadas = ref([])
const cargandoSector = ref(false)

const idComida = computed(() => kiosco.comida?.idApi ?? null)
const sectorOrdenados = computed(() => sectores.value)
const personasSectorPendientes = computed(() =>
  personasSector.value
    .filter(
      (p) => estadoDeComida(p, idComida.value) === 'pendiente' && !props.incluidos.includes(p.id),
    )
    .sort((a, b) => a.apellido.localeCompare(b.apellido, 'es')),
)

function avisar(texto, error = false) {
  mensaje.value = texto
  hayError.value = error
}

function limpiarMensaje() {
  mensaje.value = ''
  hayError.value = false
}

/**
 * Entrega las personas elegidas a la pantalla, respetando el máximo por entrega.
 *
 * @param {object[]} personas - personas con sus comidas.
 * @returns {boolean} true si se agregaron.
 */
function agregar(personas) {
  const nuevas = personas.filter((p) => !props.incluidos.includes(p.id))
  if (nuevas.length > props.lugares) {
    avisar(`Una entrega puede incluir hasta ${props.maximo} personas.`, true)
    return false
  }
  emit('agregar', personas)
  return true
}

// ---------- DNI ----------

function agregarDigito(digito) {
  if (dni.value.length < 8) dni.value += digito
  limpiarMensaje()
}

function borrarDigito() {
  dni.value = dni.value.slice(0, -1)
  limpiarMensaje()
}

function limpiarDni() {
  dni.value = ''
  limpiarMensaje()
}

async function buscarDni() {
  if (!dniValido.value || buscando.value || props.bloqueado) return
  buscando.value = true
  limpiarMensaje()
  try {
    const persona = await personaPorDni(dni.value)
    if (!persona) {
      avisar(
        `No encontramos a nadie con el DNI ${formatoDni(dni.value)}. Revisalo o buscá por nombre.`,
        true,
      )
    } else if (agregar([persona])) {
      avisar(`Agregaste a ${persona.nombre} ${persona.apellido}.`)
      dni.value = ''
    }
  } catch (error) {
    avisar(error?.detalle ?? 'No se pudo realizar la búsqueda.', true)
  } finally {
    buscando.value = false
  }
}

// ---------- nombre ----------

function agregarLetra(letra) {
  if (texto.value.length < 40) texto.value += letra
}

function borrarLetra() {
  texto.value = texto.value.slice(0, -1)
}

function limpiarTexto() {
  texto.value = ''
}

async function buscarNombre() {
  const buscado = texto.value.trim()
  if (buscado.length < MIN_LETRAS) {
    resultados.value = []
    limpiarMensaje()
    return
  }
  const pedido = ++pedidoNombre
  buscando.value = true
  try {
    const encontradas = await personasPorNombre(buscado)
    if (pedido !== pedidoNombre) return // llegó una respuesta vieja: se ignora
    resultados.value = encontradas
    if (encontradas.length === 0) avisar('No encontramos personas con ese nombre.')
    else limpiarMensaje()
  } catch (error) {
    if (pedido === pedidoNombre) avisar(error?.detalle ?? 'No se pudo realizar la búsqueda.', true)
  } finally {
    if (pedido === pedidoNombre) buscando.value = false
  }
}

watch(texto, () => {
  clearTimeout(esperaNombre)
  esperaNombre = setTimeout(buscarNombre, ESPERA_ESCRITURA_MS)
})

function elegirResultado(persona) {
  if (agregar([persona])) {
    avisar(`Agregaste a ${persona.nombre} ${persona.apellido}.`)
    texto.value = ''
    resultados.value = []
  }
}

// ---------- sector ----------

async function cargarSectores() {
  sectorElegido.value = null
  if (idComida.value === null) return
  cargandoSector.value = true
  limpiarMensaje()
  try {
    sectores.value = await sectoresConPendientes(idComida.value)
    if (sectores.value.length === 0) avisar('No quedan comidas pendientes de entrega.')
  } catch (error) {
    avisar(error?.detalle ?? 'No se pudieron cargar los sectores.', true)
  } finally {
    cargandoSector.value = false
  }
}

async function elegirSector(sector) {
  cargandoSector.value = true
  limpiarMensaje()
  try {
    personasSector.value = await personasPorSector(sector.id, idComida.value)
    sectorElegido.value = sector
    marcadas.value = personasSectorPendientes.value.slice(0, props.lugares).map((p) => p.id)
  } catch (error) {
    avisar(error?.detalle ?? 'No se pudieron cargar las personas del sector.', true)
  } finally {
    cargandoSector.value = false
  }
}

function alternarMarca(id) {
  if (marcadas.value.includes(id)) {
    marcadas.value = marcadas.value.filter((m) => m !== id)
  } else if (marcadas.value.length >= props.lugares) {
    avisar(`Una entrega puede incluir hasta ${props.maximo} personas.`, true)
  } else {
    limpiarMensaje()
    marcadas.value = [...marcadas.value, id]
  }
}

function agregarMarcadas() {
  const elegidas = personasSectorPendientes.value.filter((p) => marcadas.value.includes(p.id))
  if (elegidas.length && agregar(elegidas)) {
    avisar(
      `Agregaste ${elegidas.length} ${elegidas.length === 1 ? 'persona' : 'personas'} de ${sectorElegido.value.nombre}.`,
    )
    sectorElegido.value = null
    cargarSectores()
  }
}

watch(modo, (nuevo) => {
  limpiarMensaje()
  if (nuevo === 'sector') cargarSectores()
})

// si cambia la comida (a mano o por la hora), los pendientes por sector ya no valen
watch(idComida, () => {
  if (modo.value === 'sector') cargarSectores()
})

// ---------- teclado físico o lector ----------

function teclaFisica(evento) {
  if (props.bloqueado || evento.ctrlKey || evento.metaKey || evento.altKey) return
  if (evento.target instanceof HTMLElement && evento.target.closest('input, textarea, select'))
    return
  if (modo.value === 'dni') {
    if (/^\d$/.test(evento.key)) agregarDigito(evento.key)
    else if (evento.key === 'Backspace') borrarDigito()
    else if (evento.key === 'Enter') buscarDni()
  } else if (modo.value === 'nombre') {
    if (/^[\p{L} ]$/u.test(evento.key)) agregarLetra(evento.key.toUpperCase())
    else if (evento.key === 'Backspace') borrarLetra()
  }
}

onMounted(() => window.addEventListener('keydown', teclaFisica))
onBeforeUnmount(() => {
  window.removeEventListener('keydown', teclaFisica)
  clearTimeout(esperaNombre)
})
</script>

<template>
  <section class="busqueda" aria-label="Buscar a la persona">
    <div class="segmentado modos" role="group" aria-label="Buscar por">
      <button
        v-for="m in MODOS"
        :key="m.id"
        type="button"
        :aria-pressed="modo === m.id"
        @click="modo = m.id"
      >
        <IconoLinea :nombre="m.icono" :tamano="18" />
        {{ m.nombre }}
      </button>
    </div>

    <!-- DNI -->
    <template v-if="modo === 'dni'">
      <VisorDni :valor="dni" :error="hayError" id-mensaje="mensaje-busqueda" />
      <p
        id="mensaje-busqueda"
        class="ayuda"
        :class="{ error: hayError }"
        :role="hayError ? 'alert' : 'status'"
      >
        {{ mensaje || 'Teclado numérico o lector: Enter busca.' }}
      </p>
      <TecladoNumerico
        :deshabilitado="bloqueado"
        :buscar-deshabilitado="!dniValido"
        :buscando="buscando"
        @digito="agregarDigito"
        @borrar="borrarDigito"
        @limpiar="limpiarDni"
        @buscar="buscarDni"
      />
    </template>

    <!-- nombre -->
    <template v-else-if="modo === 'nombre'">
      <output class="texto-visor" aria-label="Nombre o apellido buscado">
        <span v-if="texto">{{ texto }}</span>
        <span v-else class="placeholder">Escribí un nombre o apellido</span>
        <span class="cursor" aria-hidden="true" />
      </output>
      <p
        id="mensaje-busqueda"
        class="ayuda"
        :class="{ error: hayError }"
        :role="hayError ? 'alert' : 'status'"
      >
        {{
          mensaje || (texto.length >= MIN_LETRAS ? '' : `Escribí al menos ${MIN_LETRAS} letras.`)
        }}
      </p>
      <ul v-if="resultados.length" class="resultados" aria-label="Personas encontradas">
        <li v-for="persona in resultados" :key="persona.id">
          <button
            type="button"
            class="resultado"
            :disabled="bloqueado || incluidos.includes(persona.id)"
            @click="elegirResultado(persona)"
          >
            <span class="avatar numeros" aria-hidden="true">{{ iniciales(persona) }}</span>
            <span class="datos">
              <strong class="nombre">{{ persona.nombre }} {{ persona.apellido }}</strong>
              <span class="detalle numeros">
                DNI {{ formatoDni(persona.dni) }}
                <template v-if="kiosco.nombreDeSector(persona.sector_id)">
                  · {{ kiosco.nombreDeSector(persona.sector_id) }}</template
                >
              </span>
            </span>
            <EtiquetaMenu
              v-if="persona.comidas[idComida]?.menu"
              :menu="persona.comidas[idComida].menu.nombre"
            />
            <span v-if="Object.keys(persona.comidas).length === 0" class="ya"
              >Sin comidas autorizadas hoy</span
            >
            <span v-if="incluidos.includes(persona.id)" class="ya">En el retiro</span>
          </button>
        </li>
      </ul>
      <TecladoLetras
        :deshabilitado="bloqueado"
        @letra="agregarLetra"
        @borrar="borrarLetra"
        @limpiar="limpiarTexto"
      />
    </template>

    <!-- sector -->
    <template v-else>
      <p
        id="mensaje-busqueda"
        class="ayuda"
        :class="{ error: hayError }"
        :role="hayError ? 'alert' : 'status'"
      >
        {{
          mensaje ||
          (sectorElegido
            ? ''
            : `Sectores con ${kiosco.comida?.nombre.toLowerCase()} pendiente hoy.`)
        }}
      </p>

      <ul v-if="!sectorElegido" class="sectores" aria-label="Sectores con comidas pendientes">
        <li v-for="sector in sectorOrdenados" :key="sector.id">
          <button
            type="button"
            class="sector"
            :disabled="bloqueado || cargandoSector"
            @click="elegirSector(sector)"
          >
            <span class="sector-nombre">{{ sector.nombre }}</span>
            <span class="sector-cantidad numeros">
              {{ sector.pendientes }}<span class="visually-hidden"> pendientes</span>
            </span>
          </button>
        </li>
      </ul>

      <template v-else>
        <div class="sector-cabecera">
          <button type="button" class="boton boton-secundario" @click="sectorElegido = null">
            <IconoLinea nombre="flecha-izq" :tamano="18" />
            Sectores
          </button>
          <h3 class="sector-titulo">{{ sectorElegido.nombre }}</h3>
        </div>
        <p v-if="personasSectorPendientes.length === 0" class="ayuda">
          No quedan personas de este sector con la comida pendiente.
        </p>
        <ul v-else class="resultados" aria-label="Personas del sector">
          <li v-for="persona in personasSectorPendientes" :key="persona.id">
            <label class="resultado marcable" :class="{ marcada: marcadas.includes(persona.id) }">
              <input
                type="checkbox"
                class="visually-hidden"
                :checked="marcadas.includes(persona.id)"
                :disabled="bloqueado"
                @change="alternarMarca(persona.id)"
              />
              <span class="casilla" aria-hidden="true">
                <IconoLinea v-if="marcadas.includes(persona.id)" nombre="check" :tamano="16" />
              </span>
              <span class="datos">
                <strong class="nombre">{{ persona.nombre }} {{ persona.apellido }}</strong>
                <span class="detalle numeros">DNI {{ formatoDni(persona.dni) }}</span>
              </span>
              <EtiquetaMenu
                v-if="persona.comidas[idComida]?.menu"
                :menu="persona.comidas[idComida].menu.nombre"
              />
            </label>
          </li>
        </ul>
        <button
          type="button"
          class="boton boton-primario agregar"
          :disabled="bloqueado || marcadas.length === 0"
          @click="agregarMarcadas"
        >
          Agregar {{ marcadas.length }} {{ marcadas.length === 1 ? 'persona' : 'personas' }} al
          retiro
        </button>
      </template>
    </template>
  </section>
</template>

<style scoped>
.busqueda {
  display: grid;
  align-content: start;
  gap: 12px;
  min-height: 0;
}

.modos {
  display: flex;
}

.modos button {
  flex: 1;
  justify-content: center;
  min-height: 46px;
  touch-action: manipulation;
}

.ayuda {
  min-height: 1.4em;
  margin: 0;
  font-size: 14px;
  font-weight: 560;
  color: var(--texto-suave);
  text-align: center;
}

.ayuda.error {
  color: var(--rechazado);
}

.texto-visor {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 64px;
  padding: 0 16px;
  font-size: 28px;
  font-weight: 700;
  font-stretch: 110%;
  letter-spacing: 0.04em;
  color: var(--texto);
  background: var(--superficie);
  border: 2px solid var(--datos);
  border-radius: 16px;
  box-shadow:
    var(--sombra),
    0 0 0 5px color-mix(in srgb, var(--datos) 16%, transparent);
}

.placeholder {
  font-size: 20px;
  font-weight: 500;
  font-stretch: 100%;
  letter-spacing: 0;
  color: var(--texto-tenue);
}

.cursor {
  width: 3px;
  height: 30px;
  margin-left: 4px;
  background: var(--datos);
  animation: parpadeo 1s steps(1) infinite;
}

.resultados,
.sectores {
  display: grid;
  gap: 8px;
  max-height: 34vh;
  margin: 0;
  padding: 0;
  overflow-y: auto;
  list-style: none;
}

.sectores {
  grid-template-columns: repeat(2, minmax(0, 1fr));
  max-height: none;
}

.resultado {
  position: relative;
  display: flex;
  gap: 12px;
  align-items: center;
  width: 100%;
  min-height: 68px;
  padding: 8px 14px;
  font: inherit;
  color: var(--texto);
  text-align: left;
  cursor: pointer;
  touch-action: manipulation;
  background: var(--superficie);
  border: 1.5px solid var(--borde);
  border-radius: 14px;
}

.resultado:hover:not(:disabled) {
  border-color: var(--datos);
}

.resultado:focus-visible,
.marcable:has(input:focus-visible) {
  outline: none;
  box-shadow: var(--foco);
}

.resultado:disabled {
  opacity: 0.55;
  cursor: default;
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

.datos {
  display: grid;
  flex: 1;
  min-width: 0;
}

.nombre {
  font-size: 15.5px;
  font-weight: 680;
  overflow-wrap: anywhere;
}

.detalle {
  font-size: 13px;
  color: var(--texto-suave);
}

.ya {
  font-size: 12.5px;
  font-weight: 650;
  color: var(--texto-tenue);
}

.sector {
  display: flex;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  min-height: 64px;
  padding: 8px 14px;
  font: inherit;
  color: var(--texto);
  text-align: left;
  cursor: pointer;
  touch-action: manipulation;
  background: var(--superficie);
  border: 1.5px solid var(--borde);
  border-radius: 14px;
}

.sector:hover:not(:disabled) {
  border-color: var(--datos);
}

.sector:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.sector:disabled {
  opacity: 0.55;
}

.sector-nombre {
  font-size: 15.5px;
  font-weight: 660;
}

.sector-cantidad {
  font-size: 20px;
  font-weight: 760;
  color: var(--datos);
}

.sector-cabecera {
  display: flex;
  gap: 12px;
  align-items: center;
}

.sector-titulo {
  font-size: 17px;
  font-stretch: 115%;
  font-weight: 720;
}

.marcable.marcada {
  background: var(--celeste-fondo);
  border-color: var(--datos);
}

.casilla {
  display: grid;
  flex: none;
  width: 24px;
  height: 24px;
  color: var(--sobre-activo);
  background: var(--superficie);
  border: 1.8px solid var(--borde-fuerte);
  border-radius: 6px;
  place-items: center;
}

.marcada .casilla {
  background: var(--activo);
  border-color: var(--activo);
}

.agregar {
  min-height: 64px;
  font-size: 17px;
  touch-action: manipulation;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

@keyframes parpadeo {
  50% {
    opacity: 0;
  }
}
</style>
