<script setup>
/**
 * Pantalla del kiosco del Sector Comedor: entrega de comidas.
 *
 * Flujo de tres pasos, siempre igual: 1 Buscar (por DNI, nombre o sector) → 2 Revisar el
 * retiro (las fichas de las personas, la comida en curso y quién retira) → 3 Entregar
 * (resumen para confirmar y mensaje de entrega registrada, que vuelve solo a la búsqueda).
 *
 * El retiro puede tener varias personas, pero cada entrega es de una sola comida: la comida
 * en curso. A cada persona se le entrega solo si esa comida está autorizada y pendiente.
 * Si la API rechaza la entrega (400 o 409), no se registra nada: se muestran las personas
 * afectadas y se vuelven a pedir los datos del retiro. Tras 60 s sin uso, la pantalla
 * descarta el retiro para que la persona siguiente no vea los datos de la anterior.
 */
import { computed, nextTick, ref, watch } from 'vue'
import { comidaConCantidad } from '@/utils/comidas'
import { horaLocal } from '@/utils/fechas'
import { crearEntrega } from '../servicio'
import { personaPorDni } from '../busquedas'
import { estadoDeComida } from '../estados'
import { validarTercero } from '../validaciones'
import { useKioscoStore } from '../useKiosco'
import { useInactividad } from '../useInactividad'
import PasosKiosco from '../componentes/PasosKiosco.vue'
import PanelBusqueda from '../componentes/PanelBusqueda.vue'
import BandejaRetiro from '../componentes/BandejaRetiro.vue'
import DialogoEntrega from '../componentes/DialogoEntrega.vue'
import EntregaRegistrada from '../componentes/EntregaRegistrada.vue'

const SEGUNDOS_INACTIVIDAD = 60

const kiosco = useKioscoStore()

const personas = ref([]) // personas del retiro, con sus comidas
const excluidos = ref([]) // ids de las que el usuario sacó de esta entrega
const eleccion = ref({ tipo: 'persona', id: null }) // quién retira
const tercero = ref({ dni: '', nombre: '', apellido: '' })
const erroresTercero = ref({})
const erroresEntrega = ref([]) // errores generales de la última entrega
const erroresPersona = ref({}) // los que corresponden a una persona: { [person_id]: mensaje }
const confirmando = ref(false)
const enviando = ref(false)
const registrada = ref(null) // { resumen, personas } tras entregar

const comida = computed(() => kiosco.comida)
// a quiénes se les entrega ahora: tienen la comida en curso autorizada, pendiente y no las sacaron
const elegibles = computed(() =>
  personas.value.filter(
    (p) =>
      !excluidos.value.includes(p.id) && estadoDeComida(p, comida.value?.idApi) === 'pendiente',
  ),
)
const lugares = computed(() => kiosco.maxPersonas - personas.value.length)
const sinConexion = computed(() => !kiosco.enLinea)
const bloqueadoBusqueda = computed(
  () => sinConexion.value || confirmando.value || kiosco.turnoAbierto || registrada.value !== null,
)
const paso = computed(() => {
  if (registrada.value || confirmando.value) return 3
  return personas.value.length ? 2 : 1
})

const nombreResponsable = computed(() => {
  if (eleccion.value.tipo === 'tercero') {
    return `${tercero.value.nombre} ${tercero.value.apellido}`.trim() || 'otra persona'
  }
  const persona = elegibles.value.find((p) => p.id === eleccion.value.id)
  return persona ? `${persona.nombre} ${persona.apellido}` : ''
})

// si quien retira deja de entrar en la entrega, se elige a la primera persona
watch(
  elegibles,
  (lista) => {
    if (eleccion.value.tipo === 'persona' && !lista.some((p) => p.id === eleccion.value.id)) {
      eleccion.value = { tipo: 'persona', id: lista[0]?.id ?? null }
    }
  },
  { immediate: true },
)

const { restante } = useInactividad({
  segundos: SEGUNDOS_INACTIVIDAD,
  activa: computed(() => personas.value.length > 0 && registrada.value === null && !enviando.value),
  alVencer: vaciar,
})

/**
 * Pone una persona en el retiro: si ya estaba, actualiza sus datos.
 *
 * @param {object} persona - persona con sus comidas.
 */
function poner(persona) {
  const posicion = personas.value.findIndex((p) => p.id === persona.id)
  if (posicion >= 0) personas.value[posicion] = persona
  else personas.value.push(persona)
}

/**
 * Suma personas que eligió el usuario. Los errores de una entrega anterior ya no valen.
 *
 * @param {object[]} nuevas - personas con sus comidas.
 */
function agregar(nuevas) {
  nuevas.forEach(poner)
  erroresEntrega.value = []
  erroresPersona.value = {}
  // en tablet vertical el retiro queda debajo del teclado: se lo lleva a la vista
  nextTick(() => document.querySelector('.bandeja')?.scrollIntoView?.({ behavior: 'smooth', block: 'nearest' }))
}

function quitar(id) {
  delete erroresPersona.value[id]
  personas.value = personas.value.filter((p) => p.id !== id)
  excluidos.value = excluidos.value.filter((e) => e !== id)
}

function alternar(id) {
  excluidos.value = excluidos.value.includes(id)
    ? excluidos.value.filter((e) => e !== id)
    : [...excluidos.value, id]
}

/** Descarta el retiro en curso y vuelve a la búsqueda. */
function vaciar() {
  personas.value = []
  excluidos.value = []
  eleccion.value = { tipo: 'persona', id: null }
  tercero.value = { dni: '', nombre: '', apellido: '' }
  erroresTercero.value = {}
  erroresEntrega.value = []
  erroresPersona.value = {}
  confirmando.value = false
}

function pedirConfirmacion() {
  erroresEntrega.value = []
  erroresPersona.value = {}
  if (eleccion.value.tipo === 'tercero') {
    erroresTercero.value = validarTercero(tercero.value)
    if (Object.keys(erroresTercero.value).length) return
  }
  confirmando.value = true
}

/** El responsable tal como lo espera la API: una persona del retiro o un tercero. */
function responsableParaApi() {
  if (eleccion.value.tipo === 'tercero') {
    const { dni, nombre, apellido } = tercero.value
    return { dni, nombre: nombre.trim(), apellido: apellido.trim() }
  }
  return { person_id: eleccion.value.id }
}

async function confirmar() {
  if (enviando.value) return
  enviando.value = true
  const entregadas = [...elegibles.value]
  const quienRetira = nombreResponsable.value
  try {
    const entrega = await crearEntrega({
      personas: entregadas.map((p) => p.id),
      id_tipo_comida: comida.value.idApi,
      responsable: responsableParaApi(),
    })
    confirmando.value = false
    registrada.value = {
      resumen: `${entregadas.length} ${comidaConCantidad(comida.value.nombre, entregadas.length)} a las ${horaLocal(entrega.fecha) || horaLocal(new Date().toISOString())}. Retiró ${quienRetira}.`,
      personas: entregadas.map((p) => ({
        id: p.id,
        nombre: `${p.nombre} ${p.apellido}`,
        menu: p.comidas[comida.value.idApi]?.menu?.nombre ?? '',
      })),
    }
  } catch (error) {
    confirmando.value = false
    const porPersona = error?.erroresPorPersona ?? []
    erroresPersona.value = Object.fromEntries(porPersona.map((e) => [e.person_id, e.mensaje]))
    // los que no son de una persona quedan en el cartel de arriba
    const todos = error?.errores ?? [error?.detalle ?? 'No se pudo registrar la entrega.']
    erroresEntrega.value = todos.filter((m) => !porPersona.some((e) => e.mensaje === m.trim()))
    if (error?.status === 400 || error?.status === 409) await refrescar()
  } finally {
    enviando.value = false
  }
}

/** Vuelve a pedir las comidas de cada persona: lo que se veía ya no es cierto. */
async function refrescar() {
  await Promise.all(
    personas.value.map(async (persona) => {
      try {
        const actual = await personaPorDni(persona.dni)
        if (actual) poner(actual) // sin borrar los errores que se están mostrando
      } catch {
        // se deja lo que había: el error de la entrega ya está en pantalla
      }
    }),
  )
}

function siguiente() {
  registrada.value = null
  vaciar()
}
</script>

<template>
  <div class="vista">
    <h1 class="visually-hidden">Entrega de comidas</h1>
    <PasosKiosco :actual="paso" />

    <div class="cuerpo">
      <div class="izquierda">
        <PanelBusqueda
          :lugares="lugares"
          :maximo="kiosco.maxPersonas"
          :incluidos="personas.map((p) => p.id)"
          :bloqueado="bloqueadoBusqueda"
          @agregar="agregar"
        />
      </div>

      <BandejaRetiro
        v-model:eleccion="eleccion"
        v-model:tercero="tercero"
        :personas="personas"
        :excluidos="excluidos"
        :elegibles="elegibles"
        :errores="erroresEntrega"
        :errores-persona="erroresPersona"
        :errores-tercero="erroresTercero"
        :nombre-responsable="nombreResponsable"
        :restante="restante"
        :segundos="SEGUNDOS_INACTIVIDAD"
        :deshabilitado="sinConexion || enviando"
        @quitar="quitar"
        @alternar="alternar"
        @vaciar="vaciar"
        @entregar="pedirConfirmacion"
      />
    </div>

    <DialogoEntrega
      v-if="confirmando"
      :personas="elegibles"
      :comida="comida"
      :responsable="nombreResponsable"
      :enviando="enviando"
      @cerrar="confirmando = false"
      @confirmar="confirmar"
    />

    <EntregaRegistrada
      v-if="registrada"
      :resumen="registrada.resumen"
      :personas="registrada.personas"
      @siguiente="siguiente"
    />
  </div>
</template>

<style scoped>
.vista {
  display: grid;
  grid-template-rows: auto minmax(0, 1fr);
  gap: 12px;
  height: 100%;
  min-height: 0;
  padding: 14px 24px 22px;
}

.cuerpo {
  display: grid;
  grid-template-columns: minmax(0, 520px) minmax(0, 1fr);
  gap: 20px;
  min-height: 0;
}

.izquierda {
  min-height: 0;
  padding: 2px;
  overflow-y: auto;
}

.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
  white-space: nowrap;
}

/* tablet vertical y pantallas chicas: una columna, el teclado arriba y el retiro abajo */
@media (width <= 900px) and (orientation: portrait), (width <= 760px) {
  .vista {
    grid-template-rows: auto auto; /* la pantalla se desplaza: cada parte mide lo que necesita */
    align-content: start;
    padding: 12px 16px 20px;
    overflow-y: auto;
  }

  .cuerpo {
    grid-template-columns: minmax(0, 1fr);
    grid-auto-rows: auto;
    min-height: auto;
  }

  .izquierda {
    min-height: auto; /* sin esto, el teclado se achica y el retiro se le sube encima */
    overflow: visible;
  }

  .cuerpo > :last-child {
    min-height: 360px;
  }
}
</style>
