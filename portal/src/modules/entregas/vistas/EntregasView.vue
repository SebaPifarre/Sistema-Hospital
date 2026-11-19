<script setup>
/**
 * Pantalla del kiosco del Sector Comedor: entrega de la comida a una persona.
 *
 * Flujo lineal, siempre igual: buscar por DNI con el teclado en pantalla → revisar las
 * comidas autorizadas de la persona y elegir la comida → confirmar con un resumen →
 * mensaje de entrega registrada y vuelta automática a la búsqueda.
 *
 * Los errores de la búsqueda y de la entrega se muestran en la propia pantalla (los
 * requests van con sinAviso). Ante un 400 o un 409 al entregar se vuelven a pedir las
 * comidas de la persona, porque lo que se veía ya no es cierto.
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { listarTiposComida } from '@/api/catalogos'
import { COMIDAS } from '@/utils/comidas'
import { hoy } from '@/utils/fechas'
import { buscarComidasAutorizadas, crearEntrega } from '../servicio'
import { agruparPorPersona, estadoDeComida } from '../estados'
import { comidaEnCurso } from '../comidaEnCurso'
import { DNI_MAXIMO, validarDni } from '../validaciones'
import TecladoNumerico from '../componentes/TecladoNumerico.vue'
import SelectorComida from '../componentes/SelectorComida.vue'
import TarjetaPersona from '../componentes/TarjetaPersona.vue'

const SEGUNDOS_VUELTA = 5 // tras entregar, vuelve solo a la búsqueda

/** @type {import('vue').Ref<'buscar'|'revisar'|'confirmar'|'listo'>} */
const paso = ref('buscar')
const dni = ref('')
const persona = ref(null)
const buscando = ref(false)
const enviando = ref(false)
const mensajeBusqueda = ref('')
const erroresEntrega = ref([])
const segundosRestantes = ref(SEGUNDOS_VUELTA)
const tipos = ref([]) // tipos de comida de la API: [{ id, nombre }]
const comidaId = ref(comidaEnCurso())
const enCurso = ref(comidaEnCurso())
let temporizador = null

/**
 * Pasa un texto a minúsculas y sin tildes, para comparar nombres.
 *
 * @param {string} texto - texto a normalizar.
 * @returns {string} el texto normalizado.
 */
function normalizar(texto) {
  return texto
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase()
}

// COMIDAS + el id que tiene cada una en la API (se relacionan por el nombre)
const comidas = computed(() =>
  COMIDAS.map((comida) => ({
    ...comida,
    idApi: tipos.value.find((t) => normalizar(t.nombre) === normalizar(comida.nombre))?.id ?? null,
  })),
)
const comidaActual = computed(() => comidas.value.find((c) => c.id === comidaId.value))
const estadoActual = computed(() =>
  persona.value ? estadoDeComida(persona.value, comidaActual.value.idApi) : null,
)
const menuActual = computed(
  () => persona.value?.comidas[comidaActual.value.idApi]?.menu?.nombre ?? null,
)
const puedeEntregar = computed(
  () => estadoActual.value === 'pendiente' && comidaActual.value.idApi !== null,
)
const dniValido = computed(() => validarDni(dni.value) === null)
const avisoDni = computed(() => (dni.value && !dniValido.value ? 'El DNI tiene 7 u 8 dígitos' : ''))

/** Mensaje que explica por qué la comida elegida no se puede entregar. */
const motivoNoEntrega = computed(() => {
  if (estadoActual.value === 'entregada') {
    return `${comidaActual.value.nombre} ya fue entregada a esta persona.`
  }
  if (estadoActual.value === 'no-autorizada') {
    return `Esta persona no tiene autorizado el ${comidaActual.value.nombre.toLowerCase()} de hoy.`
  }
  return ''
})

/**
 * Agrega un dígito al DNI, hasta el máximo.
 *
 * @param {string} digito - dígito del teclado.
 */
function agregarDigito(digito) {
  if (dni.value.length < DNI_MAXIMO) dni.value += digito
  mensajeBusqueda.value = ''
}

function borrarDigito() {
  dni.value = dni.value.slice(0, -1)
  mensajeBusqueda.value = ''
}

function limpiarDni() {
  dni.value = ''
  mensajeBusqueda.value = ''
}

/**
 * Pide las comidas autorizadas de hoy para el DNI ingresado.
 *
 * @returns {Promise<object|null>} la persona con sus comidas, o null si no tiene ninguna.
 * @throws el error de la API, con la forma { status, detalle }.
 */
async function consultarPersona() {
  const hoyTexto = hoy()
  const { comidas: filas } = await buscarComidasAutorizadas({
    dni: dni.value,
    fecha_desde: hoyTexto,
    fecha_hasta: hoyTexto,
  })
  return agruparPorPersona(filas)[0] ?? null
}

async function buscar() {
  if (!dniValido.value || buscando.value) return
  buscando.value = true
  mensajeBusqueda.value = ''
  erroresEntrega.value = []
  try {
    persona.value = await consultarPersona()
    if (persona.value) {
      comidaId.value = enCurso.value
      paso.value = 'revisar'
    } else {
      mensajeBusqueda.value = 'No hay comidas autorizadas para ese DNI el día de hoy.'
    }
  } catch (error) {
    mensajeBusqueda.value = error?.detalle ?? 'No se pudo realizar la búsqueda.'
  } finally {
    buscando.value = false
  }
}

async function confirmar() {
  if (enviando.value || !puedeEntregar.value) return
  enviando.value = true
  erroresEntrega.value = []
  try {
    // una sola persona: ella es el responsable del retiro por defecto
    await crearEntrega({ personas: [persona.value.id], id_tipo_comida: comidaActual.value.idApi })
    paso.value = 'listo'
    iniciarVuelta()
  } catch (error) {
    erroresEntrega.value = error?.errores ?? [error?.detalle ?? 'No se pudo registrar la entrega.']
    paso.value = 'revisar'
    if (error?.status === 400 || error?.status === 409) await recargarPersona()
  } finally {
    enviando.value = false
  }
}

/** Vuelve a pedir las comidas de la persona (lo que se veía ya no es cierto). */
async function recargarPersona() {
  try {
    persona.value = (await consultarPersona()) ?? persona.value
  } catch {
    // se deja lo que había: el error de la entrega ya está en pantalla
  }
}

function iniciarVuelta() {
  segundosRestantes.value = SEGUNDOS_VUELTA
  temporizador = setInterval(() => {
    segundosRestantes.value -= 1
    if (segundosRestantes.value <= 0) reiniciar()
  }, 1000)
}

/** Descarta la operación en curso y vuelve a la búsqueda. */
function reiniciar() {
  clearInterval(temporizador)
  temporizador = null
  paso.value = 'buscar'
  dni.value = ''
  persona.value = null
  mensajeBusqueda.value = ''
  erroresEntrega.value = []
  comidaId.value = enCurso.value
}

/**
 * Permite escribir el DNI también con un teclado físico (útil en una notebook).
 *
 * @param {KeyboardEvent} evento - tecla presionada.
 */
function teclaFisica(evento) {
  if (paso.value !== 'buscar' || evento.ctrlKey || evento.metaKey || evento.altKey) return
  if (/^\d$/.test(evento.key)) agregarDigito(evento.key)
  else if (evento.key === 'Backspace') borrarDigito()
  else if (evento.key === 'Enter') buscar()
}

onMounted(async () => {
  window.addEventListener('keydown', teclaFisica)
  try {
    tipos.value = await listarTiposComida()
  } catch {
    // el cliente HTTP ya mostró el aviso; sin los tipos no se puede entregar
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', teclaFisica)
  clearInterval(temporizador)
})
</script>

<template>
  <section class="kiosco-entrega">
    <!-- 1. BUSCAR -->
    <div v-if="paso === 'buscar'" class="tarjeta panel">
      <h1 class="titulo">Ingresá el DNI</h1>
      <label class="dni-etiqueta" for="dni-kiosco">DNI de la persona</label>
      <!-- solo lectura y sin teclado del sistema: se escribe con el teclado en pantalla -->
      <input
        id="dni-kiosco"
        class="dni-campo"
        :value="dni"
        readonly
        inputmode="none"
        autocomplete="off"
        placeholder="Sin puntos"
        :aria-invalid="avisoDni ? 'true' : 'false'"
        aria-describedby="dni-mensaje"
      />
      <p
        id="dni-mensaje"
        class="mensaje"
        :class="{ 'mensaje-error': mensajeBusqueda }"
        role="status"
      >
        {{ mensajeBusqueda || avisoDni }}
      </p>
      <TecladoNumerico
        :buscar-deshabilitado="!dniValido"
        :buscando="buscando"
        @digito="agregarDigito"
        @borrar="borrarDigito"
        @limpiar="limpiarDni"
        @buscar="buscar"
      />
    </div>

    <!-- 2. REVISAR las comidas de la persona y elegir la comida -->
    <div v-else-if="paso === 'revisar'" class="columna">
      <div v-if="erroresEntrega.length" class="alerta" role="alert">
        <strong>No se pudo registrar la entrega</strong>
        <ul>
          <li v-for="(texto, i) in erroresEntrega" :key="i">{{ texto }}</li>
        </ul>
      </div>

      <TarjetaPersona :persona="persona" :comidas="comidas" :elegida="comidaId" />
      <SelectorComida v-model="comidaId" :comidas="comidas" :en-curso="enCurso" />

      <p v-if="motivoNoEntrega" class="mensaje" role="status">{{ motivoNoEntrega }}</p>

      <div class="acciones">
        <button type="button" class="boton boton-secundario grande" @click="reiniciar">
          Nueva búsqueda
        </button>
        <button
          type="button"
          class="boton boton-primario grande"
          :disabled="!puedeEntregar"
          @click="paso = 'confirmar'"
        >
          Entregar {{ comidaActual.nombre.toLowerCase() }}
        </button>
      </div>
    </div>

    <!-- 3. CONFIRMAR con el resumen -->
    <div v-else-if="paso === 'confirmar'" class="tarjeta panel columna">
      <h1 class="titulo">Confirmá la entrega</h1>
      <dl class="resumen">
        <div>
          <dt>Persona</dt>
          <dd>{{ persona.apellido }}, {{ persona.nombre }} · DNI {{ persona.dni }}</dd>
        </div>
        <div>
          <dt>Comida</dt>
          <dd>{{ comidaActual.nombre }}</dd>
        </div>
        <div>
          <dt>Menú</dt>
          <dd>{{ menuActual }}</dd>
        </div>
        <div>
          <dt>Retira</dt>
          <dd>La misma persona</dd>
        </div>
      </dl>
      <div class="acciones">
        <button
          type="button"
          class="boton boton-secundario grande"
          :disabled="enviando"
          @click="paso = 'revisar'"
        >
          Volver
        </button>
        <button
          type="button"
          class="boton boton-primario grande"
          :disabled="enviando"
          @click="confirmar"
        >
          {{ enviando ? 'Registrando…' : 'Confirmar entrega' }}
        </button>
      </div>
    </div>

    <!-- 4. LISTO -->
    <div v-else class="tarjeta panel listo" role="status">
      <span class="listo-marca" aria-hidden="true">✓</span>
      <h1 class="titulo">Entrega registrada</h1>
      <p class="listo-detalle">
        {{ comidaActual.nombre }} para {{ persona.apellido }}, {{ persona.nombre }}
      </p>
      <p class="mensaje">Volviendo a la búsqueda en {{ segundosRestantes }} s</p>
      <button type="button" class="boton boton-primario grande" @click="reiniciar">
        <IconoLinea nombre="buscar" :tamano="22" />
        Nueva búsqueda
      </button>
    </div>
  </section>
</template>

<style scoped>
.kiosco-entrega {
  max-width: 760px;
  margin: 0 auto;
}

.panel {
  padding: 24px;
}

.columna {
  display: grid;
  gap: 16px;
}

.titulo {
  margin: 0 0 16px;
  font-size: 1.6rem;
}

.dni-etiqueta {
  display: block;
  margin-bottom: 6px;
  font-weight: 650;
  color: var(--texto-suave);
}

.dni-campo {
  width: 100%;
  min-height: 72px;
  padding: 0 16px;
  font: inherit;
  font-size: 2.4rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-align: center;
  color: var(--texto);
  background: var(--superficie-suave);
  border: 2px solid var(--borde);
  border-radius: var(--radio-chico);
}

.mensaje {
  min-height: 1.5em;
  margin: 8px 0 12px;
  font-size: 1.05rem;
  color: var(--texto-suave);
}

.mensaje-error {
  font-weight: 650;
  color: var(--rechazado);
}

.alerta {
  padding: 14px 18px;
  color: var(--rechazado);
  background: var(--rechazado-fondo);
  border-radius: var(--radio-chico);
}

.alerta ul {
  margin: 6px 0 0;
  padding-left: 20px;
}

.acciones {
  display: grid;
  grid-template-columns: 1fr 2fr;
  gap: 12px;
}

.grande {
  min-height: 64px;
  font-size: 1.2rem;
}

.resumen {
  display: grid;
  gap: 10px;
  margin: 0;
}

.resumen div {
  display: grid;
  grid-template-columns: 110px 1fr;
  gap: 12px;
  align-items: baseline;
  padding: 12px 14px;
  background: var(--superficie-suave);
  border-radius: var(--radio-chico);
}

.resumen dt {
  font-weight: 650;
  color: var(--texto-suave);
}

.resumen dd {
  margin: 0;
  font-size: 1.3rem;
  font-weight: 700;
}

.listo {
  display: grid;
  justify-items: center;
  gap: 8px;
  text-align: center;
}

.listo-marca {
  display: grid;
  place-items: center;
  width: 96px;
  height: 96px;
  font-size: 3.4rem;
  color: var(--sobre-activo);
  background: var(--autorizado-solido);
  border-radius: 50%;
}

.listo-detalle {
  margin: 0;
  font-size: 1.4rem;
  font-weight: 650;
}

@media (width <= 600px) {
  .acciones {
    grid-template-columns: 1fr;
  }

  .resumen div {
    grid-template-columns: 1fr;
    gap: 2px;
  }
}
</style>
