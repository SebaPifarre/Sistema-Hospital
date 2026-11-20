<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import FiltrosReporte from '../componentes/FiltrosReporte.vue'
import GraficoResumen from '../componentes/GraficoResumen.vue'
import DistribucionMenus from '../componentes/DistribucionMenus.vue'
import DistribucionSectores from '../componentes/DistribucionSectores.vue'
import EvolucionPeriodo from '../componentes/EvolucionPeriodo.vue'
import ExportarReporteCsv from '../componentes/ExportarReporteCsv.vue'
import { obtenerErrorFiltrosReporte } from '../validaciones'
import {
  descargarResumen,
  obtenerEvolucionPeriodo,
  obtenerDistribucionPorMenu,
  obtenerDistribucionPorSector,
  obtenerFiltrosDisponibles,
  obtenerReportes,
} from '../servicio'

const AGRUPACIONES = [
  { id: 'dia', nombre: 'Día' },
  { id: 'semana', nombre: 'Semana' },
  { id: 'mes', nombre: 'Mes' },
  { id: 'sector', nombre: 'Sector' },
  { id: 'tipo_comida', nombre: 'Tipo de comida' },
  { id: 'tipo_menu', nombre: 'Tipo de menú' },
]
const CONDICIONES = [
  { id: 'todas', nombre: 'Todas' },
  { id: 'regulares', nombre: 'Regulares' },
  { id: 'excepciones', nombre: 'Excepciones' },
  { id: 'residentes', nombre: 'Residentes' },
]
const filtros = reactive({
  fecha_desde: '',
  fecha_hasta: '',
  sector: '',
  tipo_comida: '',
  tipo_menu: '',
  estado: '',
  agrupar_por: 'dia',
  condicion: 'todas',
})
const filtrosAplicados = ref({ ...filtros })
const opciones = reactive({ sectores: [], comidas: [], menus: [] })
const resumenes = ref({ pedidos: [], autorizaciones: [], entregas: [] })
const distribucionMenus = ref([])
const distribucionSectores = ref([])
const evolucionPeriodo = ref([])
const cargando = ref(true)
const cargandoOpciones = ref(true)
const errorCarga = ref(false)
const descargando = ref(false)
const tipoCsv = ref('pedidos')
const vistaTabla = ref(false)
const errorFechas = ref('')

const filasGrafico = computed(() => {
  const grupos = new Map()
  const asegurarGrupo = (agrupacion) => {
    if (!grupos.has(agrupacion)) {
      grupos.set(agrupacion, {
        agrupacion,
        pedidas: 0,
        autorizadas: 0,
        entregadas: 0,
        regulares: 0,
        excepciones: 0,
        residentes: 0,
        total_solicitudes: 0,
        diferencia: 0,
      })
    }
    return grupos.get(agrupacion)
  }

  for (const fila of resumenes.value.pedidos) {
    const grupo = asegurarGrupo(fila.agrupacion)
    grupo.pedidas = Number(fila.total ?? 0)
    grupo.regulares = Number(fila.regulares ?? 0)
    grupo.excepciones = Number(fila.excepciones ?? 0)
    grupo.residentes = Number(fila.residentes ?? 0)
  }
  for (const fila of resumenes.value.autorizaciones) {
    const grupo = asegurarGrupo(fila.agrupacion)
    grupo.autorizadas = Number(fila.total_autorizadas ?? 0)
    grupo.total_solicitudes = Number(fila.total_solicitudes ?? 0)
    grupo.diferencia = Number(fila.diferencia ?? 0)
  }
  for (const fila of resumenes.value.entregas) {
    asegurarGrupo(fila.agrupacion).entregadas = Number(fila.total_entregadas ?? 0)
  }

  for (const grupo of grupos.values()) {
    grupo.autorizadas_sin_entregar = Math.max(0, grupo.autorizadas - grupo.entregadas)
  }

  const filas = [...grupos.values()]
  const temporal = ['dia', 'semana', 'mes'].includes(filtrosAplicados.value.agrupar_por)
  return filas.sort((a, b) =>
    temporal
      ? a.agrupacion.localeCompare(b.agrupacion)
      : b.pedidas - a.pedidas || a.agrupacion.localeCompare(b.agrupacion),
  )
})

const sumarCampo = (filas, campo) => filas.reduce((total, fila) => total + Number(fila[campo] ?? 0), 0)
const totalPedidas = computed(() => sumarCampo(resumenes.value.pedidos, 'total'))
const totalAutorizadas = computed(() => sumarCampo(resumenes.value.autorizaciones, 'total_autorizadas'))
const totalEntregadas = computed(() => sumarCampo(resumenes.value.entregas, 'total_entregadas'))
const totalPendientes = computed(() => Math.max(0, sumarCampo(resumenes.value.autorizaciones, 'diferencia')))
const totalExcepciones = computed(() => sumarCampo(resumenes.value.pedidos, 'excepciones'))
const totalRegulares = computed(() => sumarCampo(resumenes.value.pedidos, 'regulares'))
const cantidadGrupos = computed(() => filasGrafico.value.length)
const maximoMenu = computed(() => Math.max(1, ...distribucionMenus.value.map((menu) => menu.total)))
const datosDistribucionMenus = computed(() => ({
  ancho: 440,
  alto: Math.max(210, distribucionMenus.value.length * 66 + 32),
  filas: distribucionMenus.value.map((menu, indice) => ({
    ...menu,
    y: 26 + indice * 66,
    anchoBarra: (menu.total / maximoMenu.value) * 220,
    clase: claseMenu(menu.nombre),
  })),
}))
const maximoSector = computed(() => Math.max(1, ...distribucionSectores.value.map((sector) => Number(sector.total ?? 0))))
const datosDistribucionSectores = computed(() => ({
  ancho: 440,
  alto: Math.max(210, distribucionSectores.value.length * 66 + 32),
  filas: distribucionSectores.value.map((sector, indice) => ({
    ...sector,
    total: Number(sector.total ?? 0),
    y: 26 + indice * 66,
    anchoBarra: (Number(sector.total ?? 0) / maximoSector.value) * 220,
  })),
}))
const datosEvolucionPeriodo = computed(() => {
  const agrupacionSeleccionada = filtrosAplicados.value.agrupar_por
  const temporal = ['dia', 'semana', 'mes'].includes(agrupacionSeleccionada)
  const agrupacionTemporal = temporal
    ? agrupacionSeleccionada
    : 'dia'
  const filas = evolucionPeriodo.value.map((fila) => temporal
    ? { periodo: fila.agrupacion, agrupacion: 'Total filtrado', total: fila.total }
    : fila)
  const periodosDatos = [...new Set(filas.map((fila) => fila.periodo))].sort()
  // El período seleccionado limita la consulta; el eje muestra solo fechas con solicitudes.
  const periodos = periodosDatos
  const grupos = !temporal
    ? [...new Set(filas.map((fila) => fila.agrupacion))].sort((a, b) => a.localeCompare(b, 'es'))
    : ['Total filtrado']
  const ancho = 960
  const alto = 340
  const izquierda = 48
  const arriba = 18
  const areaAncho = ancho - izquierda - 18
  const areaAlto = alto - arriba - 52
  const totalPorGrupoPeriodo = new Map(filas.map((fila) => [`${fila.periodo}|${fila.agrupacion}`, Number(fila.total ?? 0)]))
  const maximo = Math.max(1, ...filas.map((fila) => Number(fila.total ?? 0)))
  const x = (indice) => izquierda + (periodos.length <= 1 ? areaAncho / 2 : (indice / (periodos.length - 1)) * areaAncho)
  const y = (valor) => arriba + areaAlto - (valor / maximo) * areaAlto
  const colores = ['#2878b5', '#db8b24', '#3b9465', '#b45266', '#7454a3', '#31959a', '#bd5a24', '#61783a']
  return {
    ancho, alto, izquierda, areaAlto,
    guias: Array.from({ length: 5 }, (_, indice) => ({
      y: arriba + (areaAlto * indice) / 4,
      valor: Math.round((maximo * (4 - indice)) / 4).toLocaleString('es-AR'),
    })),
    etiquetas: periodos.map((periodo, indice) => ({
      x: x(indice),
      texto: formatearPeriodo(periodo, agrupacionTemporal),
      mostrar: periodos.length <= 7 || indice === periodos.length - 1 || indice % Math.ceil(periodos.length / 6) === 0,
    })),
    series: grupos.map((grupo, indice) => {
      const valores = periodos.map((periodo) => ({
        x: x(periodos.indexOf(periodo)),
        y: y(totalPorGrupoPeriodo.get(`${periodo}|${grupo}`) ?? 0),
        valor: totalPorGrupoPeriodo.get(`${periodo}|${grupo}`) ?? 0,
        agrupacion: periodo,
      }))
      return {
        id: grupo,
        nombre: grupo,
        color: colores[indice % colores.length],
        puntos: valores.map((punto) => `${punto.x},${punto.y}`).join(' '),
        valores,
      }
    }),
  }
})

const datosGrafico = computed(() => {
  const ancho = 760
  const alto = 280
  const izquierda = 48
  const derecha = 18
  const arriba = 18
  const abajo = 42
  const areaAncho = ancho - izquierda - derecha
  const areaAlto = alto - arriba - abajo
  const maximo = Math.max(1, ...filasGrafico.value.flatMap((fila) => [fila.pedidas, fila.autorizadas, fila.entregadas]))
  const x = (indice) => izquierda + (filasGrafico.value.length <= 1 ? areaAncho / 2 : (indice / (filasGrafico.value.length - 1)) * areaAncho)
  const y = (valor) => arriba + areaAlto - (valor / maximo) * areaAlto
  const series = [
    { id: 'pedidas', nombre: 'Pedidas', campo: 'pedidas', clase: 'serie-pedidas' },
    { id: 'autorizadas', nombre: 'Autorizadas', campo: 'autorizadas', clase: 'serie-autorizadas' },
    { id: 'entregadas', nombre: 'Entregadas', campo: 'entregadas', clase: 'serie-entregadas' },
  ].map((serie) => ({
    ...serie,
    puntos: filasGrafico.value.map((fila, indice) => `${x(indice)},${y(fila[serie.campo])}`).join(' '),
    valores: filasGrafico.value.map((fila, indice) => ({
      x: x(indice),
      y: y(fila[serie.campo]),
      valor: fila[serie.campo],
      agrupacion: nombreAgrupacion(fila.agrupacion),
    })),
  }))

  return {
    ancho,
    alto,
    izquierda,
    arriba,
    areaAncho,
    areaAlto,
    maximo,
    series,
    guias: Array.from({ length: 5 }, (_, indice) => {
      const valor = (maximo * (4 - indice)) / 4
      return { y: arriba + (areaAlto * indice) / 4, valor: Math.round(valor).toLocaleString('es-AR') }
    }),
    etiquetas: filasGrafico.value.map((fila, indice) => ({
      x: x(indice),
      texto: nombreAgrupacion(fila.agrupacion),
      mostrar: filasGrafico.value.length <= 7 || indice === filasGrafico.value.length - 1 || indice % Math.ceil(filasGrafico.value.length / 6) === 0,
    })),
  }
})

function parametros(estado) {
  return Object.fromEntries(Object.entries(estado).filter(([, valor]) => valor !== ''))
}

function formatearPeriodo(periodo, agrupacion) {
  const fecha = String(periodo).slice(0, 10)
  if (agrupacion === 'dia' && /^\d{4}-\d{2}-\d{2}$/.test(fecha)) {
    return `${fecha.slice(8, 10)}/${fecha.slice(5, 7)}/${fecha.slice(0, 4)}`
  }
  if (agrupacion === 'mes' && /^\d{4}-\d{2}$/.test(periodo)) {
    return `${periodo.slice(5, 7)}/${periodo.slice(0, 4)}`
  }
  return periodo
}

async function cargarResumenes() {
  cargando.value = true
  errorCarga.value = false
  try {
    resumenes.value = await obtenerReportes(parametros(filtrosAplicados.value))
  } catch {
    errorCarga.value = true
  } finally {
    cargando.value = false
  }
}

async function cargarDistribucionMenus() {
  const menus = opciones.menus.filter(
    (menu) => !filtrosAplicados.value.tipo_menu || Number(menu.id) === Number(filtrosAplicados.value.tipo_menu),
  )
  try {
    distribucionMenus.value = await obtenerDistribucionPorMenu(menus, parametros(filtrosAplicados.value))
  } catch {
    distribucionMenus.value = []
  }
}

async function cargarDistribucionSectores() {
  const filtrosSector = { ...parametros(filtrosAplicados.value), agrupar_por: 'sector' }
  delete filtrosSector.tipo_comida
  delete filtrosSector.tipo_menu
  try {
    distribucionSectores.value = await obtenerDistribucionPorSector(filtrosSector)
  } catch {
    distribucionSectores.value = []
  }
}

async function cargarEvolucionPeriodo() {
  const filtrosEvolucion = parametros(filtrosAplicados.value)
  const agrupacion = ['dia', 'semana', 'mes'].includes(filtrosAplicados.value.agrupar_por)
    ? filtrosAplicados.value.agrupar_por
    : 'dia'
  try {
    const agrupacionSeleccionada = filtrosAplicados.value.agrupar_por
    const agrupacionSerie = ['dia', 'semana', 'mes'].includes(agrupacionSeleccionada)
      ? ''
      : agrupacionSeleccionada
    evolucionPeriodo.value = await obtenerEvolucionPeriodo(filtrosEvolucion, agrupacion, agrupacionSerie)
  } catch {
    evolucionPeriodo.value = []
  }
}

async function cargarPagina() {
  cargandoOpciones.value = true
  try {
    Object.assign(opciones, await obtenerFiltrosDisponibles())
  } catch {
    // El cliente HTTP ya muestra el error; se puede consultar igual sin los catálogos.
  } finally {
    cargandoOpciones.value = false
  }
  await Promise.all([cargarResumenes(), cargarDistribucionMenus(), cargarDistribucionSectores(), cargarEvolucionPeriodo()])
}

function validarFiltros(estado, { csv = false } = {}) {
  errorFechas.value = obtenerErrorFiltrosReporte(estado, {
    csv,
    tipoCsv: tipoCsv.value,
    opciones,
    agrupaciones: AGRUPACIONES,
    condiciones: CONDICIONES,
  })
  return !errorFechas.value
}

async function aplicarFiltros() {
  if (!validarFiltros(filtros)) return
  Object.assign(filtrosAplicados.value, filtros)
  await Promise.all([cargarResumenes(), cargarDistribucionMenus(), cargarDistribucionSectores(), cargarEvolucionPeriodo()])
}

async function exportarCsv() {
  if (!validarFiltros(filtrosAplicados.value, { csv: true })) return
  descargando.value = true
  try {
    await descargarResumen(tipoCsv.value, parametros(filtrosAplicados.value))
  } catch {
    // El cliente HTTP ya muestra el error.
  } finally {
    descargando.value = false
  }
}

function claseMenu(nombre) {
  const normalizado = nombre.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
  if (normalizado.includes('vegetar')) return 'vegetariano'
  if (normalizado.includes('celiac')) return 'celiaco'
  return 'general'
}

function nombreAgrupacion(valor) {
  if (filtrosAplicados.value.agrupar_por === 'dia' && /^\d{4}-\d{2}-\d{2}/.test(valor)) {
    const [anio, mes, dia] = valor.slice(0, 10).split('-')
    return `${dia}/${mes}/${anio}`
  }
  return valor
}

onMounted(cargarPagina)
</script>

<template>
  <div class="reportes">
  <EncabezadoPagina icono="reportes" titulo="Reportes y estadísticas" bajada="Seguimiento de pedidos, autorizaciones y entregas del Servicio de Alimentación." />
  <FiltrosReporte :filtros="filtros" :opciones="opciones" :agrupaciones="AGRUPACIONES" :condiciones="CONDICIONES" :cargando-opciones="cargandoOpciones" :cargando="cargando" :error="errorFechas" @aplicar="aplicarFiltros" @limpiar-error="errorFechas = ''" />
  <section class="indicadores" aria-label="Indicadores del período" aria-live="polite">
    <article class="tarjeta indicador" style="--indicador-k: var(--graf-pedidas)">
      <span class="indicador-etiqueta"><i></i> Solicitudes pedidas</span>
      <strong class="indicador-valor numeros">{{ totalPedidas.toLocaleString('es-AR') }}</strong>
      <span class="indicador-detalle">{{ cantidadGrupos }} {{ cantidadGrupos === 1 ? 'grupo' : 'grupos' }} consultados</span>
    </article>
    <article class="tarjeta indicador" style="--indicador-k: var(--graf-autorizadas)">
      <span class="indicador-etiqueta"><i></i> Autorizadas</span>
      <strong class="indicador-valor numeros">{{ totalAutorizadas.toLocaleString('es-AR') }}</strong>
      <span class="indicador-detalle">Sobre {{ sumarCampo(resumenes.autorizaciones, 'total_solicitudes').toLocaleString('es-AR') }} solicitudes</span>
    </article>
    <article class="tarjeta indicador" style="--indicador-k: var(--graf-entregadas)">
      <span class="indicador-etiqueta"><i></i> Entregadas</span>
      <strong class="indicador-valor numeros">{{ totalEntregadas.toLocaleString('es-AR') }}</strong>
      <span class="indicador-detalle">Comidas registradas</span>
    </article>
    <article class="tarjeta indicador" style="--indicador-k: var(--excepcion)">
      <span class="indicador-etiqueta"><i></i> Sin autorizar</span>
      <strong class="indicador-valor numeros">{{ totalPendientes.toLocaleString('es-AR') }}</strong>
      <span class="indicador-detalle">Diferencia del período</span>
    </article>
    <article class="tarjeta indicador" style="--indicador-k: var(--excepcion)">
      <span class="indicador-etiqueta"><i></i> Excepciones</span>
      <strong class="indicador-valor numeros">{{ totalExcepciones.toLocaleString('es-AR') }}</strong>
      <span class="indicador-detalle">De {{ totalRegulares.toLocaleString('es-AR') }} solicitudes regulares</span>
    </article>
  </section>


  <section class="panel-graficos" aria-label="Gráficos del reporte">
    <GraficoResumen :filas-grafico="filasGrafico" :datos-grafico="datosGrafico" :filtros="filtrosAplicados" :agrupaciones="AGRUPACIONES" :cantidad-grupos="cantidadGrupos" :cargando="cargando" :error-carga="errorCarga" :nombre-agrupacion="nombreAgrupacion" @reintentar="cargarPagina" />
    <DistribucionMenus :cargando="cargando" :distribucion-menus="distribucionMenus" :datos-distribucion-menus="datosDistribucionMenus" />
    <DistribucionSectores :cargando="cargando" :distribucion-sectores="distribucionSectores" :datos-distribucion-sectores="datosDistribucionSectores" />
    <EvolucionPeriodo :cargando="cargando" :datos="datosEvolucionPeriodo" />
  </section>
  <ExportarReporteCsv v-model:tipo-csv="tipoCsv" :descargando="descargando" @exportar="exportarCsv" />
  </div>
</template>

<style scoped>.reportes :deep(.panel-filtros),
.reportes :deep(.tarjeta-grafico),
.reportes :deep(.panel-csv){
  border: 1px solid color-mix(in srgb, var(--borde) 70%, transparent);
}.reportes :deep(.panel-filtros){
  margin-bottom: 18px;
  padding: 22px;
}.reportes :deep(.panel-titulo),
.reportes :deep(.cabecera-grafico),
.reportes :deep(.cabecera-csv){
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}.reportes :deep(.panel-titulo){ margin-bottom: 18px; }.reportes :deep(.panel-titulo h2),
.reportes :deep(.cabecera-grafico h2),
.reportes :deep(.cabecera-csv h2){ margin: 0; font-size: 1.08rem; }.reportes :deep(.panel-titulo p),
.reportes :deep(.cabecera-csv p){ margin: 5px 0 0; color: var(--texto-suave); font-size: .88rem; }.reportes :deep(.etiqueta-filtros),
.reportes :deep(.conteo-resultados){ display: inline-flex; align-items: center; gap: 7px; color: var(--texto-suave); font-size: .82rem; font-weight: 600; white-space: nowrap; }.reportes :deep(.formulario-filtros){ display: grid; grid-template-columns: repeat(4, minmax(130px, 1fr)); align-items: end; gap: 14px; }.reportes :deep(.campo){ min-width: 0; }.reportes :deep(.campo label){ font-size: .82rem; }.reportes :deep(.control){ min-width: 0; }.reportes :deep(.control input),
.reportes :deep(.control select){ font-size: .9rem; }.reportes :deep(.campo-agrupacion){ grid-column: span 2; }.reportes :deep(.boton-aplicar){ min-height: 44px; }.reportes :deep(.boton-aplicar){ display: inline-flex; align-items: center; justify-content: center; gap: 8px; }.reportes :deep(.mensaje-filtros){ margin-top: 14px; }.reportes :deep(.indicadores){ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 18px; }.reportes :deep(.indicador){
  position: relative;
  display: flex;
  min-width: 0;
  min-height: 136px;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  gap: 5px;
  overflow: hidden;
  padding: 16px 18px;
  background: linear-gradient(155deg, var(--superficie) 45%, color-mix(in srgb, var(--indicador-k) 16%, var(--superficie)) 130%);
  border: 1px solid color-mix(in srgb, var(--indicador-k) 14%, var(--borde));
  border-radius: var(--radio);
}.reportes :deep(.indicador::after){
  position: absolute;
  top: -38px;
  right: -34px;
  width: 92px;
  height: 92px;
  content: '';
  border: 12px solid color-mix(in srgb, var(--indicador-k) 16%, transparent);
  border-radius: 50%;
  pointer-events: none;
}.reportes :deep(.indicador-etiqueta){ display: inline-flex; align-items: center; gap: 8px; color: var(--texto-suave); font-size: .82rem; font-weight: 640; }.reportes :deep(.indicador-etiqueta i){ width: 10px; height: 10px; flex: none; background: var(--indicador-k); border-radius: 3px; }.reportes :deep(.indicador-valor){ z-index: 1; max-width: 120%; font-size: clamp(1.65rem, 2.5vw, 2.15rem); font-weight: 750; line-height: 1.15; }.reportes :deep(.indicador-detalle){ color: var(--texto-tenue); font-size: .8rem; }.reportes :deep(.panel-graficos){ display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(270px, 1fr); gap: 16px; margin-bottom: 18px; }.reportes :deep(.tarjeta-grafico){ min-width: 0; padding: 20px; border-radius: var(--radio); }.reportes :deep(.cabecera-grafico){ min-height: 48px; align-items: center; margin-bottom: 14px; }.reportes :deep(.sobrelinea){ display: block; margin-bottom: 3px; color: var(--datos); font-size: .72rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }.reportes :deep(.boton-tabla){ display: inline-flex; align-items: center; gap: 6px; min-height: 36px; padding: 7px 10px; font-size: .8rem; white-space: nowrap; }.reportes :deep(.grafico-svg-contenedor){ min-width: 0; }.reportes :deep(.grafico-svg){ display: block; width: 100%; min-height: 230px; overflow: visible; }.reportes :deep(.linea-guia){ stroke: var(--borde); stroke-width: 1; }.reportes :deep(.linea-eje){ stroke: var(--borde-fuerte, var(--borde)); stroke-width: 1.2; }.reportes :deep(.texto-eje){ fill: var(--texto-tenue); font-family: var(--fuente); font-size: 11.5px; }.reportes :deep(.etiqueta-eje){ font-size: 10.5px; }.reportes :deep(.grafico-svg .linea-serie){ fill: none; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1; stroke-dashoffset: 1; animation: dibujar-linea 1.4s ease forwards; }.reportes :deep(.punto-serie){ stroke: var(--superficie); stroke-width: 2.5; }.reportes :deep(.serie-pedidas){ stroke: var(--graf-pedidas); fill: var(--graf-pedidas); }.reportes :deep(.serie-autorizadas){ stroke: var(--graf-autorizadas); fill: var(--graf-autorizadas); }.reportes :deep(.serie-entregadas){ stroke: var(--graf-entregadas); fill: var(--graf-entregadas); }
@keyframes dibujar-linea { to { stroke-dashoffset: 0; } }.reportes :deep(.leyenda-grafico){ display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; margin: 0 0 10px; }.reportes :deep(.leyenda-item){ display: inline-flex; align-items: center; gap: 6px; color: var(--texto-suave); font-size: .76rem; }.reportes :deep(.leyenda-item i){ width: 11px; height: 11px; border-radius: 3px; }.reportes :deep(.leyenda-pedidas){ background: var(--graf-pedidas); }.reportes :deep(.leyenda-autorizadas){ background: var(--graf-autorizadas); }.reportes :deep(.leyenda-entregadas){ background: var(--graf-entregadas); }.reportes :deep(.pie-grafico){ display: flex; justify-content: space-between; gap: 10px; padding-top: 10px; color: var(--texto-tenue); border-top: 1px solid var(--borde); font-size: .75rem; }.reportes :deep(.estado){ display: flex; min-height: 190px; flex-direction: column; align-items: center; justify-content: center; padding: 20px 12px; text-align: center; }.reportes :deep(.estado h3){ margin: 0 0 5px; font-size: .95rem; }.reportes :deep(.estado p){ margin: 0; color: var(--texto-suave); font-size: .84rem; }.reportes :deep(.estado-grafico){ min-height: 270px; }.reportes :deep(.estado-grafico .boton){ margin-top: 12px; }.reportes :deep(.estado-cargando){ display: flex; align-items: center; justify-content: center; gap: 9px; min-height: 180px; color: var(--texto-suave); font-size: .86rem; }.reportes :deep(.girando){ width: 17px; height: 17px; border: 2px solid var(--borde); border-top-color: var(--datos); border-radius: 50%; animation: girar .7s linear infinite; }
@keyframes girar { to { transform: rotate(360deg); } }.reportes :deep(.grafico-menu-svg){ display: block; width: 100%; min-height: 220px; overflow: visible; }.reportes :deep(.texto-menu-svg),
.reportes :deep(.valor-menu-svg){ fill: var(--texto-suave); font-family: var(--fuente); font-size: 12px; }.reportes :deep(.valor-menu-svg){ fill: var(--texto); font-weight: 700; }.reportes :deep(.pista-menu-svg){ fill: var(--superficie-suave); }.reportes :deep(.barra-menu-svg){ transform-box: fill-box; transform-origin: left center; animation: crecer-barra .8s ease both; }
@keyframes crecer-barra { from { transform: scaleX(0); } }.reportes :deep(.menu-general){ fill: var(--texto-tenue); }.reportes :deep(.menu-vegetariano){ fill: var(--vegetariano); }.reportes :deep(.menu-celiaco){ fill: var(--celiaco); }.reportes :deep(.estado-menus){ min-height: 220px; color: var(--texto-suave); font-size: .84rem; }.reportes :deep(.tabla-contenedor){ max-height: 365px; overflow: auto; }.reportes :deep(.desplazable){ width: 100%; overflow-x: auto; }.reportes :deep(.tabla-reportes){ width: 100%; border-collapse: separate; border-spacing: 0; text-align: left; font-size: .8rem; }.reportes :deep(.tabla-reportes th),
.reportes :deep(.tabla-reportes td){ padding: 11px 12px; border-bottom: 1px solid var(--borde); white-space: nowrap; }.reportes :deep(.tabla-reportes thead th){ position: sticky; top: 0; color: var(--encabezado-tabla-texto, var(--superficie)); background: var(--encabezado-tabla, var(--marino)); font-weight: 650; }.reportes :deep(.tabla-reportes tbody th){ font-weight: 650; }.reportes :deep(.tabla-reportes td){ color: var(--texto-suave); text-align: right; }.reportes :deep(.tabla-reportes tbody tr:last-child > *){ border-bottom: 0; }.reportes :deep(.panel-csv){ padding: 20px; }.reportes :deep(.cabecera-csv){ align-items: center; }.reportes :deep(.acciones-csv){ display: flex; align-items: center; justify-content: flex-end; gap: 8px; }.reportes :deep(.acciones-csv .boton){ display: inline-flex; align-items: center; justify-content: center; gap: 7px; min-height: 42px; padding: 8px 12px; font-size: .82rem; white-space: nowrap; }.reportes :deep(.selector-csv){ min-width: 155px; }.reportes :deep(.selector-csv select){ min-width: 0; }

@media (max-width: 1180px) {.reportes :deep(.indicadores){ grid-template-columns: repeat(3, minmax(0, 1fr)); }.reportes :deep(.panel-graficos){ grid-template-columns: 1fr; }
}
@media (max-width: 760px) {.reportes :deep(.formulario-filtros){ grid-template-columns: repeat(2, minmax(0, 1fr)); }.reportes :deep(.campo-agrupacion){ grid-column: span 2; }
}
@media (max-width: 600px) {.reportes :deep(.panel-filtros),
.reportes :deep(.tarjeta-grafico),
.reportes :deep(.panel-csv){ padding: 16px; }.reportes :deep(.indicadores){ grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }.reportes :deep(.indicador){ min-height: 120px; padding: 13px 12px; }.reportes :deep(.indicador::after){ top: -46px; right: -45px; }.reportes :deep(.indicador-valor){ font-size: 1.6rem; }.reportes :deep(.indicador-detalle){ font-size: .72rem; }.reportes :deep(.cabecera-grafico){ align-items: flex-start; }.reportes :deep(.boton-tabla){ padding: 7px; }.reportes :deep(.boton-tabla svg){ display: none; }.reportes :deep(.grafico-svg){ min-height: 190px; }.reportes :deep(.cabecera-csv){ flex-direction: column; align-items: stretch; }.reportes :deep(.acciones-csv){ display: grid; grid-template-columns: 1fr 1fr; }.reportes :deep(.selector-csv){ grid-column: span 2; }.reportes :deep(.acciones-csv .boton){ padding: 8px; font-size: .75rem; }.reportes :deep(.pie-grafico){ flex-direction: column; gap: 3px; }
}
@media (prefers-reduced-motion: reduce) {.reportes :deep(.girando){ animation-duration: 2s; }.reportes :deep(.grafico-svg .linea-serie){ animation: none; stroke-dashoffset: 0; }.reportes :deep(.barra-menu){ animation: none; }
}
.reportes :deep(.grafico-evolucion-periodo){ grid-column: 1 / -1; }
.reportes :deep(.grafico-evolucion-periodo .grafico-svg){ min-height: 340px; }
.reportes :deep(.grafico-menus .cabecera-grafico .boton-tabla){ order: 1; }
</style>
