<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { descargarResumen, obtenerFiltrosDisponibles, obtenerResumen } from '../servicio'

const TIPOS_REPORTE = [
  { id: 'pedidos', titulo: 'Solicitudes', descripcion: 'Pedidos recibidos' },
  { id: 'autorizaciones', titulo: 'Autorizaciones', descripcion: 'Solicitudes autorizadas' },
  { id: 'entregas', titulo: 'Entregas', descripcion: 'Comidas entregadas' },
]
const AGRUPACIONES = [
  { id: 'dia', nombre: 'Día' },
  { id: 'semana', nombre: 'Semana' },
  { id: 'mes', nombre: 'Mes' },
  { id: 'sector', nombre: 'Sector' },
  { id: 'tipo_comida', nombre: 'Tipo de comida' },
  { id: 'tipo_solicitud', nombre: 'Tipo de solicitud' },
]
const CONDICIONES = [
  { id: 'todas', nombre: 'Todas las condiciones' },
  { id: 'regulares', nombre: 'Regulares' },
  { id: 'excepciones', nombre: 'Excepciones' },
  { id: 'residentes', nombre: 'Residentes' },
  { id: 'otros', nombre: 'Otros' },
]

const filtros = reactive({
  fecha_desde: '',
  fecha_hasta: '',
  sector: '',
  tipo_comida: '',
  tipo_menu: '',
  agrupar_por: 'dia',
  condicion: 'todas',
})
const filtrosAplicados = ref({ ...filtros })
const opciones = reactive({ sectores: [], comidas: [], menus: [] })
const reporteActivo = ref('pedidos')
const filas = ref([])
const cargando = ref(true)
const cargandoOpciones = ref(true)
const errorCarga = ref(false)
const descargando = ref(false)
const errorFechas = ref('')

const reporteSeleccionado = computed(() => TIPOS_REPORTE.find((reporte) => reporte.id === reporteActivo.value))
function valorPrincipal(fila) {
  if (reporteActivo.value === 'autorizaciones') return Number(fila.total_autorizadas ?? 0)
  if (reporteActivo.value === 'entregas') return Number(fila.total_entregadas ?? 0)
  return Number(fila.total ?? 0)
}
const maximaBarra = computed(() => Math.max(1, ...filas.value.map(valorPrincipal)))
const totalFilas = computed(() => filas.value.reduce((total, fila) => total + Number(fila.total ?? fila.total_solicitudes ?? 0), 0))
const totalAutorizadas = computed(() => filas.value.reduce((total, fila) => total + Number(fila.total_autorizadas ?? (reporteActivo.value === 'pedidos' ? fila.regulares : 0) ?? 0), 0))
const totalEntregadas = computed(() => filas.value.reduce((total, fila) => total + Number(fila.total_entregadas ?? 0), 0))
const totalPendientes = computed(() => filas.value.reduce((total, fila) => total + Number(fila.diferencia ?? 0), 0))
const totalComparativo = computed(() => reporteActivo.value === 'autorizaciones' ? totalFilas.value : totalAutorizadas.value)

function parametros(estado) {
  return Object.fromEntries(Object.entries(estado).filter(([, valor]) => valor !== ''))
}

async function cargarResumen() {
  cargando.value = true
  errorCarga.value = false
  try {
    filas.value = await obtenerResumen(reporteActivo.value, parametros(filtrosAplicados.value))
  } catch {
    errorCarga.value = true
  } finally {
    cargando.value = false
  }
}

async function cargarFiltros() {
  cargandoOpciones.value = true
  try {
    Object.assign(opciones, await obtenerFiltrosDisponibles())
  } catch {
    // El cliente HTTP ya informa el error. Los filtros opcionales pueden quedar vacíos.
  } finally {
    cargandoOpciones.value = false
  }
}

function validarFechas() {
  if (Boolean(filtros.fecha_desde) !== Boolean(filtros.fecha_hasta)) {
    errorFechas.value = 'Completá las dos fechas para filtrar por período.'
    return false
  }
  if (filtros.fecha_desde && filtros.fecha_desde > filtros.fecha_hasta) {
    errorFechas.value = 'La fecha desde no puede ser posterior a la fecha hasta.'
    return false
  }
  errorFechas.value = ''
  return true
}

async function aplicarFiltros() {
  if (!validarFechas()) return
  Object.assign(filtrosAplicados.value, filtros)
  await cargarResumen()
}

async function seleccionarReporte(tipo) {
  if (tipo === reporteActivo.value) return
  reporteActivo.value = tipo
  await cargarResumen()
}

async function exportarCsv() {
  if (!filtrosAplicados.value.fecha_desde || !filtrosAplicados.value.fecha_hasta) {
    errorFechas.value = 'Para descargar el CSV, indicá una fecha desde y una fecha hasta.'
    return
  }
  descargando.value = true
  try {
    await descargarResumen(reporteActivo.value, parametros(filtrosAplicados.value))
  } catch {
    // El cliente HTTP ya muestra el error.
  } finally {
    descargando.value = false
  }
}

function nombreAgrupacion(valor) {
  if (filtrosAplicados.value.agrupar_por === 'dia' && /^\d{4}-\d{2}-\d{2}/.test(valor)) {
    const [anio, mes, dia] = valor.slice(0, 10).split('-')
    return `${dia}/${mes}/${anio}`
  }
  return valor
}

onMounted(() => {
  cargarFiltros()
  cargarResumen()
})
</script>

<template>
  <EncabezadoPagina
    icono="reportes"
    titulo="Reportes y estadísticas"
    bajada="Explorá solicitudes, autorizaciones y entregas de comidas en el período que necesites."
  >
    <template #acciones>
      <button type="button" class="boton boton-secundario" :disabled="descargando" @click="exportarCsv">
        <IconoLinea nombre="descargar" />
        {{ descargando ? 'Preparando CSV…' : 'Descargar CSV' }}
      </button>
    </template>
  </EncabezadoPagina>

  <section class="tarjeta panel-filtros" aria-label="Filtros del reporte">
    <div class="panel-titulo">
      <div>
        <h2>Filtrar resultados</h2>
        <p>Combiná fechas, sector, comida y condición.</p>
      </div>
      <span class="etiqueta-filtros"><IconoLinea nombre="ajustes" :tamano="16" /> Filtros</span>
    </div>

    <form class="formulario-filtros" @submit.prevent="aplicarFiltros">
      <div class="campo">
        <label for="fecha-desde">Desde</label>
        <div class="control"><input id="fecha-desde" v-model="filtros.fecha_desde" type="date" @change="errorFechas = ''" /></div>
      </div>
      <div class="campo">
        <label for="fecha-hasta">Hasta</label>
        <div class="control"><input id="fecha-hasta" v-model="filtros.fecha_hasta" type="date" @change="errorFechas = ''" /></div>
      </div>
      <div class="campo">
        <label for="filtro-sector">Sector</label>
        <div class="control">
          <select id="filtro-sector" v-model="filtros.sector" :disabled="cargandoOpciones">
            <option value="">Todos los sectores</option>
            <option v-for="sector in opciones.sectores" :key="sector.id" :value="sector.id">{{ sector.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-comida">Tipo de comida</label>
        <div class="control">
          <select id="filtro-comida" v-model="filtros.tipo_comida" :disabled="cargandoOpciones">
            <option value="">Todas las comidas</option>
            <option v-for="comida in opciones.comidas" :key="comida.id" :value="comida.id">{{ comida.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-menu">Menú</label>
        <div class="control">
          <select id="filtro-menu" v-model="filtros.tipo_menu" :disabled="cargandoOpciones">
            <option value="">Todos los menús</option>
            <option v-for="menu in opciones.menus" :key="menu.id" :value="menu.id">{{ menu.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-condicion">Condición</label>
        <div class="control">
          <select id="filtro-condicion" v-model="filtros.condicion">
            <option v-for="condicion in CONDICIONES" :key="condicion.id" :value="condicion.id">{{ condicion.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo campo-agrupacion">
        <label for="filtro-agrupacion">Agrupar resultados por</label>
        <div class="control">
          <select id="filtro-agrupacion" v-model="filtros.agrupar_por">
            <option v-for="agrupacion in AGRUPACIONES" :key="agrupacion.id" :value="agrupacion.id">{{ agrupacion.nombre }}</option>
          </select>
        </div>
      </div>
      <button type="submit" class="boton boton-primario boton-aplicar" :disabled="cargando">
        <IconoLinea nombre="buscar" /> Aplicar filtros
      </button>
    </form>
    <p v-if="errorFechas" class="aviso aviso-error mensaje-filtros" role="alert">{{ errorFechas }}</p>
  </section>

  <nav class="pestanas-reportes" aria-label="Tipo de reporte">
    <button
      v-for="reporte in TIPOS_REPORTE"
      :key="reporte.id"
      type="button"
      class="pestana-reporte"
      :class="{ activa: reporteActivo === reporte.id }"
      :aria-pressed="reporteActivo === reporte.id"
      @click="seleccionarReporte(reporte.id)"
    >
      <span>{{ reporte.titulo }}</span>
      <small>{{ reporte.descripcion }}</small>
    </button>
  </nav>

  <section class="estadisticas" :aria-label="`Estadísticas de ${reporteSeleccionado.titulo.toLowerCase()}`" aria-live="polite">
    <article class="tarjeta tarjeta-estadistica">
      <span class="estadistica-icono icono-azul"><IconoLinea nombre="reportes" /></span>
      <div><span class="estadistica-etiqueta">{{ reporteActivo === 'pedidos' ? 'Solicitudes' : reporteActivo === 'autorizaciones' ? 'Autorizadas' : 'Entregadas' }}</span><strong class="estadistica-valor numeros">{{ (reporteActivo === 'pedidos' ? totalFilas : reporteActivo === 'autorizaciones' ? totalAutorizadas : totalEntregadas).toLocaleString('es-AR') }}</strong></div>
      <span class="estadistica-pie">{{ filas.length }} {{ filas.length === 1 ? 'grupo' : 'grupos' }}</span>
    </article>
    <article class="tarjeta tarjeta-estadistica">
      <span class="estadistica-icono icono-verde"><IconoLinea nombre="autorizaciones" /></span>
      <div><span class="estadistica-etiqueta">{{ reporteActivo === 'pedidos' ? 'Regulares' : reporteActivo === 'autorizaciones' ? 'Solicitudes' : 'Autorizadas' }}</span><strong class="estadistica-valor numeros">{{ totalComparativo.toLocaleString('es-AR') }}</strong></div>
      <span class="estadistica-pie">{{ reporteActivo === 'pedidos' ? 'Solicitudes regulares' : 'Total del período' }}</span>
    </article>
    <article class="tarjeta tarjeta-estadistica">
      <span class="estadistica-icono icono-celeste"><IconoLinea nombre="entregas" /></span>
      <div><span class="estadistica-etiqueta">Entregadas</span><strong class="estadistica-valor numeros">{{ totalEntregadas.toLocaleString('es-AR') }}</strong></div>
      <span class="estadistica-pie">Comidas registradas</span>
    </article>
    <article class="tarjeta tarjeta-estadistica">
      <span class="estadistica-icono icono-ambar"><IconoLinea nombre="reloj" /></span>
      <div><span class="estadistica-etiqueta">Pendientes</span><strong class="estadistica-valor numeros">{{ totalPendientes.toLocaleString('es-AR') }}</strong></div>
      <span class="estadistica-pie">Diferencia por completar</span>
    </article>
  </section>

  <section class="tarjeta panel-resultados" aria-label="Resultados del reporte">
    <div class="panel-titulo panel-resultados-titulo">
      <div>
        <span class="sobrelinea">{{ reporteSeleccionado.descripcion }}</span>
        <h2>{{ reporteSeleccionado.titulo }} por {{ AGRUPACIONES.find((item) => item.id === filtrosAplicados.agrupar_por)?.nombre.toLowerCase() }}</h2>
      </div>
      <span class="conteo-resultados">{{ filas.length }} {{ filas.length === 1 ? 'resultado' : 'resultados' }}</span>
    </div>

    <div v-if="cargando" class="estado estado-cargando" aria-busy="true">
      <span class="girando" aria-hidden="true"></span> Actualizando estadísticas…
    </div>
    <div v-else-if="errorCarga" class="estado">
      <span class="estado-icono"><IconoLinea nombre="reportes" :tamano="30" /></span>
      <h3>No se pudieron cargar los reportes</h3>
      <p>Revisá la conexión e intentá de nuevo.</p>
      <button type="button" class="boton boton-secundario" @click="cargarResumen">Reintentar</button>
    </div>
    <div v-else-if="filas.length === 0" class="estado">
      <span class="estado-icono"><IconoLinea nombre="buscar" :tamano="30" /></span>
      <h3>No hay resultados para estos filtros</h3>
      <p>Probá con otro período o quitá alguno de los filtros.</p>
    </div>
    <div v-else class="resultados-contenido">
      <div class="grafico" role="img" :aria-label="`Gráfico de barras de ${reporteSeleccionado.titulo.toLowerCase()} por grupo`">
        <div v-for="fila in filas" :key="fila.agrupacion" class="fila-grafico">
          <span class="grafico-etiqueta" :title="nombreAgrupacion(fila.agrupacion)">{{ nombreAgrupacion(fila.agrupacion) }}</span>
          <span class="grafico-pista"><span class="grafico-barra" :style="{ width: `${Math.max(2, valorPrincipal(fila) / maximaBarra * 100)}%` }"></span></span>
          <strong class="grafico-valor numeros">{{ valorPrincipal(fila).toLocaleString('es-AR') }}</strong>
        </div>
      </div>

      <div class="desplazable">
        <table class="tabla-reportes">
          <thead><tr>
            <th scope="col">Agrupación</th><th scope="col">Regulares</th><th scope="col">Excepciones</th>
            <th scope="col">Residentes</th><th scope="col">Otros</th>
            <th scope="col">{{ reporteActivo === 'pedidos' ? 'Solicitudes' : 'Autorizadas' }}</th>
            <th v-if="reporteActivo !== 'pedidos'" scope="col">{{ reporteActivo === 'entregas' ? 'Entregadas' : 'Total solicitudes' }}</th>
            <th v-if="reporteActivo !== 'pedidos'" scope="col">Pendientes</th>
          </tr></thead>
          <tbody><tr v-for="fila in filas" :key="fila.agrupacion">
            <th scope="row">{{ nombreAgrupacion(fila.agrupacion) }}</th>
            <td class="numeros">{{ Number(fila.regulares ?? 0).toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ Number(fila.excepciones ?? 0).toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ Number(fila.residentes ?? 0).toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ Number(fila.otros ?? 0).toLocaleString('es-AR') }}</td>
            <td class="numeros"><strong>{{ valorPrincipal(fila).toLocaleString('es-AR') }}</strong></td>
            <td v-if="reporteActivo !== 'pedidos'" class="numeros">{{ Number(reporteActivo === 'entregas' ? fila.total_entregadas : fila.total_solicitudes).toLocaleString('es-AR') }}</td>
            <td v-if="reporteActivo !== 'pedidos'" class="numeros">{{ Number(fila.diferencia ?? 0).toLocaleString('es-AR') }}</td>
          </tr></tbody>
        </table>
      </div>
    </div>
    <footer v-if="!cargando && !errorCarga && filas.length" class="pie-resultados">
      <span><IconoLinea nombre="info" :tamano="16" /> Los totales corresponden a los filtros aplicados.</span>
      <span v-if="filtrosAplicados.fecha_desde && filtrosAplicados.fecha_hasta">{{ filtrosAplicados.fecha_desde }} — {{ filtrosAplicados.fecha_hasta }}</span>
      <span v-else>Todo el período disponible</span>
    </footer>
  </section>
</template>

<style scoped>
.panel-filtros, .panel-resultados { padding: 22px; border: 1px solid color-mix(in srgb, var(--borde) 70%, transparent); }
.panel-filtros { margin-bottom: 20px; }
.panel-titulo { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 18px; }
.panel-titulo h2 { margin: 0; font-size: 1.12rem; }
.panel-titulo p { margin: 5px 0 0; color: var(--texto-suave); font-size: .9rem; }
.etiqueta-filtros, .conteo-resultados { display: inline-flex; align-items: center; gap: 7px; color: var(--texto-suave); font-size: .84rem; font-weight: 600; white-space: nowrap; }
.formulario-filtros { display: grid; grid-template-columns: repeat(4, minmax(130px, 1fr)); align-items: end; gap: 14px; }
.campo { min-width: 0; }
.campo label { font-size: .82rem; }
.control { min-width: 0; }
.control input, .control select { font-size: .9rem; }
.campo-agrupacion { grid-column: span 2; }
.boton-aplicar { min-height: 44px; }
.boton-aplicar, .panel-filtros :deep(.boton) { display: inline-flex; justify-content: center; align-items: center; gap: 8px; }
.mensaje-filtros { margin-top: 14px; }
.pestanas-reportes { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 16px; }
.pestana-reporte { display: flex; flex-direction: column; gap: 4px; min-height: 66px; padding: 12px 16px; text-align: left; font: inherit; color: var(--texto-suave); background: var(--superficie); border: 1px solid var(--borde); border-radius: var(--radio); cursor: pointer; transition: border-color .15s, background .15s, box-shadow .15s; }
.pestana-reporte span { color: var(--texto); font-size: .96rem; font-weight: 700; }
.pestana-reporte small { font-size: .8rem; }
.pestana-reporte:hover { border-color: var(--datos); }
.pestana-reporte.activa { background: color-mix(in srgb, var(--revisar-fondo) 62%, var(--superficie)); border-color: var(--datos); box-shadow: inset 0 -3px var(--datos); }
.pestana-reporte:focus-visible { outline: none; box-shadow: var(--foco); }
.estadisticas { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 20px; }
.tarjeta-estadistica { position: relative; display: grid; grid-template-columns: 42px 1fr; align-items: center; gap: 12px; min-width: 0; padding: 18px; border: 1px solid color-mix(in srgb, var(--borde) 70%, transparent); }
.estadistica-icono { display: grid; place-items: center; width: 42px; height: 42px; border-radius: 13px; }
.icono-azul { color: var(--datos); background: var(--revisar-fondo); }
.icono-verde { color: var(--autorizado); background: var(--autorizado-fondo); }
.icono-celeste { color: var(--datos); background: color-mix(in srgb, var(--barra) 22%, var(--superficie)); }
.icono-ambar { color: var(--excepcion); background: var(--excepcion-fondo); }
.tarjeta-estadistica > div { display: flex; flex-direction: column; min-width: 0; gap: 2px; }
.estadistica-etiqueta { overflow: hidden; color: var(--texto-suave); font-size: .78rem; text-overflow: ellipsis; white-space: nowrap; }
.estadistica-valor { font-size: clamp(1.35rem, 2vw, 1.8rem); line-height: 1.15; }
.estadistica-pie { grid-column: 2; color: var(--texto-tenue); font-size: .75rem; }
.panel-resultados { overflow: hidden; padding-bottom: 0; }
.panel-resultados-titulo { align-items: center; padding-bottom: 16px; border-bottom: 1px solid var(--borde); }
.panel-resultados-titulo h2 { margin-top: 4px; }
.sobrelinea { color: var(--datos); font-size: .76rem; font-weight: 700; text-transform: uppercase; letter-spacing: .07em; }
.resultados-contenido { padding: 22px 0; }
.grafico { display: flex; flex-direction: column; gap: 13px; max-height: 350px; margin-bottom: 26px; padding: 4px 2px; overflow-y: auto; }
.fila-grafico { display: grid; grid-template-columns: minmax(90px, 180px) minmax(50px, 1fr) 58px; align-items: center; gap: 12px; }
.grafico-etiqueta { overflow: hidden; color: var(--texto-suave); font-size: .84rem; text-overflow: ellipsis; white-space: nowrap; }
.grafico-pista { height: 13px; overflow: hidden; background: var(--superficie-suave); border-radius: 999px; }
.grafico-barra { display: block; height: 100%; min-width: 3px; background: linear-gradient(90deg, var(--barra), var(--datos)); border-radius: inherit; transition: width .3s ease; }
.grafico-valor { text-align: right; font-size: .84rem; }
.desplazable { width: 100%; overflow-x: auto; }
.tabla-reportes { width: 100%; border-collapse: collapse; text-align: left; font-size: .84rem; }
.tabla-reportes th, .tabla-reportes td { padding: 12px 14px; border-bottom: 1px solid var(--borde); white-space: nowrap; }
.tabla-reportes thead th { color: var(--texto-suave); background: var(--superficie-suave); font-weight: 650; }
.tabla-reportes tbody th { font-weight: 650; }
.tabla-reportes td { color: var(--texto-suave); text-align: right; }
.tabla-reportes td:first-of-type { color: var(--excepcion); }
.tabla-reportes tbody tr:last-child > * { border-bottom: 0; }
.pie-resultados { display: flex; justify-content: space-between; gap: 12px; padding: 14px 0; color: var(--texto-tenue); border-top: 1px solid var(--borde); font-size: .8rem; }
.pie-resultados span:first-child { display: inline-flex; align-items: center; gap: 6px; }
.estado { display: flex; flex-direction: column; align-items: center; padding: 42px 16px; text-align: center; }
.estado h3 { margin: 12px 0 4px; font-size: 1rem; }
.estado p { margin: 0 0 16px; color: var(--texto-suave); font-size: .9rem; }
.estado-cargando { flex-direction: row; justify-content: center; gap: 10px; color: var(--texto-suave); }
.estado-icono { display: grid; place-items: center; width: 54px; height: 54px; color: var(--datos); background: var(--revisar-fondo); border-radius: 50%; }
.girando { width: 18px; height: 18px; border: 2px solid var(--borde); border-top-color: var(--datos); border-radius: 50%; animation: girar .7s linear infinite; }
@keyframes girar { to { transform: rotate(360deg); } }

@media (max-width: 900px) {
  .formulario-filtros { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .estadisticas { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 600px) {
  .panel-filtros, .panel-resultados { padding: 16px; }
  .formulario-filtros { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
  .campo-agrupacion { grid-column: span 2; }
  .boton-aplicar { grid-column: span 2; }
  .estadisticas { gap: 9px; }
  .tarjeta-estadistica { grid-template-columns: 34px 1fr; gap: 8px; padding: 12px 10px; }
  .estadistica-icono { width: 34px; height: 34px; }
  .estadistica-pie { font-size: .68rem; }
  .pestana-reporte { padding: 10px; }
  .pestana-reporte span { font-size: .85rem; }
  .pestana-reporte small { font-size: .7rem; }
  .fila-grafico { grid-template-columns: minmax(70px, 110px) minmax(30px, 1fr) 45px; gap: 8px; }
  .pie-resultados { flex-wrap: wrap; }
}
@media (prefers-reduced-motion: reduce) {
  .girando { animation-duration: 2s; }
  .grafico-barra { transition: none; }
}
</style>
