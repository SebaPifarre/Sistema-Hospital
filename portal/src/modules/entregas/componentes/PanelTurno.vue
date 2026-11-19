<script setup>
/**
 * El turno: panel lateral que se abre desde la esquina de la barra del kiosco.
 *
 * Tiene las entregas del turno (hora, personas, sector, menús y quién retiró), los totales
 * del día (entregadas sobre autorizadas, por comida y por menú), el botón para cambiar la
 * comida a mano y el de cerrar sesión, que pide confirmación porque la sesión dura todo el
 * turno. Los datos se piden al abrirlo y con «Actualizar».
 */
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { useAuthStore } from '@/stores/auth'
import { useAvisosStore } from '@/stores/avisos'
import { comidaConCantidad } from '@/utils/comidas'
import { horaLocal, ZONA_HORARIA } from '@/utils/fechas'
import { anularEntrega, listarEntregas, resumenDelDia } from '../servicio'
import { useKioscoStore } from '../useKiosco'
import PanelLateral from './PanelLateral.vue'
import DialogoKiosko from './DialogoKiosko.vue'
import DialogoComida from './DialogoComida.vue'
import EtiquetaMenu from './EtiquetaMenu.vue'

const kiosco = useKioscoStore()
const auth = useAuthStore()
const router = useRouter()

const pestana = ref('entregas')
const cargando = ref(true)
const error = ref('')
const entregas = ref([])
const resumen = ref([])
const cambiandoComida = ref(false)
const confirmandoSalida = ref(false)
const saliendo = ref(false)
const entregaAAnular = ref(null) // la fila de la entrega que se está por anular
const anulando = ref(false)
const errorAnulacion = ref('')

const titulo = computed(() => `Turno de ${kiosco.comida?.nombre.toLowerCase() ?? ''}`)
const subtitulo = computed(() =>
  kiosco.ahora.toLocaleDateString('es-AR', {
    weekday: 'long',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: ZONA_HORARIA,
  }),
)

/**
 * Resumen de una entrega para la lista.
 *
 * @param {object} entrega - entrega que devuelve la API.
 * @returns {object} hora, texto de las personas, sector, menús y quién retiró.
 */
function filaDeEntrega(entrega) {
  const [primera, ...resto] = entrega.personas
  const cuenta = new Map()
  for (const persona of entrega.personas) {
    cuenta.set(persona.menu.nombre, (cuenta.get(persona.menu.nombre) ?? 0) + 1)
  }
  const retiro = entrega.responsable
  return {
    id: entrega.id,
    hora: horaLocal(entrega.fecha),
    cantidad: entrega.personas.length,
    personas: primera
      ? `${primera.nombre} ${primera.apellido}${resto.length ? ` y ${resto.length} ${resto.length === 1 ? 'persona' : 'personas'} más` : ''}`
      : '',
    sector: primera ? kiosco.nombreDeSector(primera.sector_id) : null,
    menus: [...cuenta].map(([menu, cantidad]) => ({ menu, cantidad })),
    retiro: `${retiro.nombre} ${retiro.apellido}`,
  }
}

const filas = computed(() => entregas.value.map(filaDeEntrega))

// totales del día por comida: [{ comida, entregadas, autorizadas, menus: [{ menu, entregadas, autorizadas }] }]
const totales = computed(() =>
  kiosco.comidas.map((comida) => {
    const delaComida = resumen.value.filter((r) => r.tipo_comida_id === comida.idApi)
    return {
      comida,
      entregadas: delaComida.reduce((suma, r) => suma + r.entregadas, 0),
      autorizadas: delaComida.reduce((suma, r) => suma + r.autorizadas, 0),
      menus: delaComida.map((r) => ({
        menu: r.tipo_menu,
        entregadas: r.entregadas,
        autorizadas: r.autorizadas,
      })),
    }
  }),
)

/**
 * Porcentaje de lo entregado sobre lo autorizado, para la barra.
 *
 * @param {number} entregadas - cantidad entregada.
 * @param {number} autorizadas - cantidad autorizada.
 * @returns {number} de 0 a 100.
 */
function porcentaje(entregadas, autorizadas) {
  return autorizadas ? Math.min(100, Math.round((entregadas / autorizadas) * 100)) : 0
}

async function cargar() {
  cargando.value = true
  error.value = ''
  try {
    const [lista, totalesDelDia] = await Promise.all([
      listarEntregas({ tipo_comida_id: kiosco.comida?.idApi, por_pagina: 50 }),
      resumenDelDia(),
    ])
    entregas.value = lista.entregas
    resumen.value = totalesDelDia.resumen
  } catch (fallo) {
    error.value = fallo?.detalle ?? 'No se pudieron cargar los datos del turno.'
  } finally {
    cargando.value = false
  }
}

/** Anula la entrega elegida y vuelve a pedir los datos del turno. */
async function anular() {
  if (anulando.value || !entregaAAnular.value) return
  anulando.value = true
  errorAnulacion.value = ''
  try {
    await anularEntrega(entregaAAnular.value.id)
    entregaAAnular.value = null
    useAvisosStore().avisar('Entrega anulada: las comidas vuelven a estar pendientes.', 'exito')
    await cargar()
  } catch (fallo) {
    errorAnulacion.value = fallo?.detalle ?? 'No se pudo anular la entrega.'
    // si ya estaba anulada o cambió, lo que se ve ya no es cierto
    if (fallo?.status === 409) cargar()
  } finally {
    anulando.value = false
  }
}

async function cerrarSesion() {
  if (saliendo.value) return
  saliendo.value = true
  await auth.logout()
  kiosco.turnoAbierto = false
  router.push({ name: 'login' })
}

onMounted(cargar)
</script>

<template>
  <PanelLateral :titulo="titulo" :subtitulo="subtitulo" @cerrar="kiosco.turnoAbierto = false">
    <div class="segmentado pestanas" role="group" aria-label="Qué ver">
      <button type="button" :aria-pressed="pestana === 'entregas'" @click="pestana = 'entregas'">
        Entregas del turno
      </button>
      <button type="button" :aria-pressed="pestana === 'totales'" @click="pestana = 'totales'">
        Totales del día
      </button>
    </div>

    <div v-if="error" class="aviso aviso-error" role="alert">
      {{ error }}
      <button type="button" class="boton boton-secundario" @click="cargar">Reintentar</button>
    </div>

    <ul v-else-if="cargando" class="esqueletos" aria-label="Cargando" aria-busy="true">
      <li v-for="n in 4" :key="n" class="esqueleto" />
    </ul>

    <template v-else-if="pestana === 'entregas'">
      <div v-if="filas.length === 0" class="vacio">
        <span class="vacio-icono" aria-hidden="true"
          ><IconoLinea nombre="entregas" :tamano="32"
        /></span>
        <h3 class="vacio-titulo">Todavía no hay entregas</h3>
        <p>
          Cuando registres entregas de {{ kiosco.comida?.nombre.toLowerCase() }} van a aparecer acá.
        </p>
      </div>
      <ol v-else class="lista" aria-label="Entregas del turno">
        <li v-for="fila in filas" :key="fila.id" class="entrega">
          <span class="hora numeros">{{ fila.hora }}</span>
          <div class="detalle">
            <div class="linea">
              <strong>{{ fila.personas }}</strong>
              <span class="pastilla pastilla-autorizado pastilla-chica">
                {{ fila.cantidad }} {{ comidaConCantidad(kiosco.comida.nombre, fila.cantidad) }}
              </span>
            </div>
            <p class="meta">
              <template v-if="fila.sector">{{ fila.sector }} · </template>retiró {{ fila.retiro }}
            </p>
            <p class="menus">
              <span v-for="m in fila.menus" :key="m.menu" class="menu-cuenta">
                <strong class="numeros">{{ m.cantidad }}</strong> <EtiquetaMenu :menu="m.menu" />
              </span>
            </p>
            <button
              type="button"
              class="boton boton-peligro anular"
              @click="((errorAnulacion = ''), (entregaAAnular = fila))"
            >
              Anular
            </button>
          </div>
        </li>
      </ol>
    </template>

    <ul v-else class="totales" aria-label="Totales del día">
      <li v-for="t in totales" :key="t.comida.id" class="total">
        <div class="total-cabecera">
          <span class="total-nombre" :class="`comida-${t.comida.id}`">
            <IconoLinea :nombre="t.comida.icono" :tamano="20" />
            {{ t.comida.nombre }}
            <span v-if="kiosco.comidaId === t.comida.id" class="en-curso">en curso</span>
          </span>
          <span class="total-numero numeros">
            <strong>{{ t.entregadas }}</strong> de {{ t.autorizadas }} entregadas
          </span>
        </div>
        <div
          class="barra"
          role="progressbar"
          :aria-valuenow="t.entregadas"
          aria-valuemin="0"
          :aria-valuemax="t.autorizadas"
          :aria-label="`${t.comida.nombre}: ${t.entregadas} de ${t.autorizadas} entregadas`"
        >
          <span
            class="barra-relleno"
            :style="{ width: `${porcentaje(t.entregadas, t.autorizadas)}%` }"
          />
        </div>
        <p v-if="t.menus.length" class="menus">
          <span v-for="m in t.menus" :key="m.menu" class="menu-cuenta">
            <EtiquetaMenu :menu="m.menu" />
            <span class="numeros">{{ m.entregadas }}/{{ m.autorizadas }}</span>
          </span>
        </p>
      </li>
      <li class="nota">Entregadas sobre autorizadas, por comida y tipo de menú.</li>
    </ul>

    <template #pie>
      <button type="button" class="boton boton-secundario" @click="cambiandoComida = true">
        <IconoLinea nombre="reloj" :tamano="20" />
        Cambiar comida
      </button>
      <button type="button" class="boton boton-secundario" :disabled="cargando" @click="cargar">
        Actualizar
      </button>
      <button type="button" class="boton boton-peligro salir" @click="confirmandoSalida = true">
        <IconoLinea nombre="salir" :tamano="20" />
        Cerrar sesión
      </button>
    </template>
  </PanelLateral>

  <DialogoComida v-if="cambiandoComida" @cerrar="cambiandoComida = false" />

  <DialogoKiosko
    v-if="entregaAAnular"
    titulo="¿Anular esta entrega?"
    :descripcion="`${entregaAAnular.cantidad} ${comidaConCantidad(kiosco.comida.nombre, entregaAAnular.cantidad)} a las ${entregaAAnular.hora}: ${entregaAAnular.personas}. Las comidas vuelven a quedar pendientes de entrega.`"
    icono="alerta"
    tono="peligro"
    @cerrar="!anulando && (entregaAAnular = null)"
  >
    <p v-if="errorAnulacion" class="aviso aviso-error" role="alert">{{ errorAnulacion }}</p>
    <template #pie>
      <button
        type="button"
        class="boton boton-secundario"
        data-foco-inicial
        :disabled="anulando"
        @click="entregaAAnular = null"
      >
        Volver
      </button>
      <button type="button" class="boton peligro-lleno" :disabled="anulando" @click="anular">
        {{ anulando ? 'Anulando…' : 'Anular entrega' }}
      </button>
    </template>
  </DialogoKiosko>

  <DialogoKiosko
    v-if="confirmandoSalida"
    titulo="¿Cerrar la sesión?"
    descripcion="La sesión dura todo el turno. Si la cerrás, vas a tener que volver a ingresar."
    icono="salir"
    tono="peligro"
    @cerrar="confirmandoSalida = false"
  >
    <template #pie>
      <button
        type="button"
        class="boton boton-secundario"
        data-foco-inicial
        @click="confirmandoSalida = false"
      >
        Cancelar
      </button>
      <button type="button" class="boton peligro-lleno" :disabled="saliendo" @click="cerrarSesion">
        Cerrar sesión
      </button>
    </template>
  </DialogoKiosko>
</template>

<style scoped>
.pestanas {
  display: flex;
}

.pestanas button {
  flex: 1;
  justify-content: center;
  min-height: 48px;
  touch-action: manipulation;
}

.boton {
  min-height: 48px;
  touch-action: manipulation;
}

.salir {
  margin-left: auto;
}

.peligro-lleno {
  color: #fff;
  background: var(--rechazado-solido);
}

.aviso-error {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
}

.esqueletos {
  display: grid;
  gap: 10px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.esqueleto {
  height: 74px;
  background: linear-gradient(
    90deg,
    var(--hundido),
    color-mix(in srgb, var(--hundido) 40%, var(--superficie)),
    var(--hundido)
  );
  background-size: 300% 100%;
  border-radius: 8px;
  animation: brillo 1.3s linear infinite;
}

.vacio {
  display: grid;
  gap: 10px;
  justify-items: center;
  padding: 32px 16px;
  color: var(--texto-suave);
  text-align: center;
}

.vacio-icono {
  display: grid;
  width: 76px;
  height: 76px;
  color: var(--datos);
  background: var(--celeste-fondo);
  border-radius: 50%;
  place-items: center;
}

.vacio-titulo {
  font-size: 17px;
  font-stretch: 115%;
  font-weight: 720;
}

.vacio p {
  max-width: 46ch;
  margin: 0;
}

.lista {
  display: grid;
  margin: 0;
  padding: 0;
  list-style: none;
}

.entrega {
  display: flex;
  gap: 16px;
  padding: 14px 0;
  border-bottom: 1px solid var(--borde);
}

.hora {
  flex: none;
  width: 52px;
  font-size: 15.5px;
  font-weight: 700;
}

.detalle {
  flex: 1;
  min-width: 0;
}

.linea {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  justify-content: space-between;
}

.meta {
  margin: 2px 0 0;
  font-size: 13.5px;
  color: var(--texto-suave);
}

.menus {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 6px 0 0;
  font-size: 13.5px;
}

.menu-cuenta {
  display: inline-flex;
  gap: 5px;
  align-items: center;
}

.anular {
  margin-top: 8px;
}

.pastilla-chica {
  min-height: 23px;
  font-size: 12.5px;
}

.totales {
  display: grid;
  gap: 20px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.total-cabecera {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: baseline;
  justify-content: space-between;
}

.total-nombre {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  font-weight: 700;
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

.en-curso {
  padding: 1px 8px;
  font-size: 12px;
  font-weight: 650;
  color: var(--datos);
  background: var(--celeste-fondo);
  border-radius: 999px;
}

.total-numero {
  font-size: 14px;
  color: var(--texto-suave);
}

.total-numero strong {
  font-size: 20px;
  font-stretch: 112%;
  color: var(--texto);
}

.barra {
  height: 12px;
  margin-top: 8px;
  overflow: hidden;
  background: var(--hundido);
  border-radius: 8px;
}

.barra-relleno {
  display: block;
  height: 100%;
  background: var(--autorizado-solido);
  border-radius: 8px;
}

.nota {
  font-size: 13px;
  color: var(--texto-tenue);
}

@keyframes brillo {
  to {
    background-position: -300% 0;
  }
}
</style>
