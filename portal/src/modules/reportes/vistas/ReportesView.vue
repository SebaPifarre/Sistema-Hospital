<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { fecha, validarCampo } from '@/utils/validaciones'
import {
  descargarResumen,
  obtenerDistribucionPorMenu,
  obtenerFiltrosDisponibles,
  obtenerReportes,
  previsualizarResumenCsv,
} from '../servicio'

const AGRUPACIONES = [
  { id: 'dia', nombre: 'Día' },
  { id: 'semana', nombre: 'Semana' },
  { id: 'mes', nombre: 'Mes' },
  { id: 'sector', nombre: 'Sector' },
  { id: 'tipo_comida', nombre: 'Tipo de comida' },
  { id: 'tipo_solicitud', nombre: 'Tipo de solicitud' },
]
const CONDICIONES = [
  { id: 'todas', nombre: 'Todas' },
  { id: 'regulares', nombre: 'Regulares' },
  { id: 'excepciones', nombre: 'Excepciones' },
]
const TIPOS_CSV = ['pedidos', 'autorizaciones', 'entregas']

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
const resumenes = ref({ pedidos: [], autorizaciones: [], entregas: [] })
const distribucionMenus = ref([])
const cargando = ref(true)
const cargandoOpciones = ref(true)
const errorCarga = ref(false)
const descargando = ref(false)
const cargandoCsv = ref(false)
const tipoCsv = ref('pedidos')
const vistaTabla = ref(false)
const vistaPreviaVisible = ref(false)
const vistaPreviaCsv = ref('')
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
        otros: 0,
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
    grupo.otros = Number(fila.otros ?? 0)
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

async function cargarPagina() {
  cargandoOpciones.value = true
  try {
    Object.assign(opciones, await obtenerFiltrosDisponibles())
  } catch {
    // El cliente HTTP ya muestra el error; se puede consultar igual sin los catálogos.
  } finally {
    cargandoOpciones.value = false
  }
  await Promise.all([cargarResumenes(), cargarDistribucionMenus()])
}

function opcionDisponible(valor, lista) {
  return lista.some((opcion) => String(opcion.id) === String(valor))
}

function validarFiltros(estado, { csv = false } = {}) {
  if (csv && !TIPOS_CSV.includes(tipoCsv.value)) {
    errorFechas.value = 'Elegí un tipo de reporte válido para exportar.'
    return false
  }

  if (estado.fecha_desde && validarCampo(estado.fecha_desde, [fecha()])) {
    errorFechas.value = 'La fecha desde no es válida.'
    return false
  }
  if (estado.fecha_hasta && validarCampo(estado.fecha_hasta, [fecha()])) {
    errorFechas.value = 'La fecha hasta no es válida.'
    return false
  }
  if (Boolean(estado.fecha_desde) !== Boolean(estado.fecha_hasta)) {
    errorFechas.value = 'Completá las dos fechas para filtrar por período.'
    return false
  }
  if (csv && (!estado.fecha_desde || !estado.fecha_hasta)) {
    errorFechas.value = 'Para descargar el CSV, indicá una fecha desde y una fecha hasta.'
    return false
  }
  if (estado.fecha_desde && estado.fecha_desde > estado.fecha_hasta) {
    errorFechas.value = 'La fecha desde no puede ser posterior a la fecha hasta.'
    return false
  }

  const filtrosCatalogo = [
    ['sector', opciones.sectores, 'El sector seleccionado ya no está disponible.'],
    ['tipo_comida', opciones.comidas, 'El tipo de comida seleccionado ya no está disponible.'],
    ['tipo_menu', opciones.menus, 'El menú seleccionado ya no está disponible.'],
  ]
  for (const [campo, lista, mensaje] of filtrosCatalogo) {
    if (estado[campo] && (!lista.length || !opcionDisponible(estado[campo], lista))) {
      errorFechas.value = mensaje
      return false
    }
  }
  if (!AGRUPACIONES.some((opcion) => opcion.id === estado.agrupar_por)) {
    errorFechas.value = 'Elegí una agrupación válida.'
    return false
  }
  if (!CONDICIONES.some((opcion) => opcion.id === estado.condicion)) {
    errorFechas.value = 'Elegí una condición válida.'
    return false
  }

  errorFechas.value = ''
  return true
}

async function aplicarFiltros() {
  if (!validarFiltros(filtros)) return
  Object.assign(filtrosAplicados.value, filtros)
  await Promise.all([cargarResumenes(), cargarDistribucionMenus()])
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

async function alternarVistaPrevia() {
  if (vistaPreviaVisible.value) {
    vistaPreviaVisible.value = false
    return
  }
  if (!validarFiltros(filtrosAplicados.value, { csv: true })) return
  cargandoCsv.value = true
  try {
    vistaPreviaCsv.value = await previsualizarResumenCsv(tipoCsv.value, parametros(filtrosAplicados.value))
    vistaPreviaVisible.value = true
  } catch {
    // El cliente HTTP ya muestra el error.
  } finally {
    cargandoCsv.value = false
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
  <EncabezadoPagina
    icono="reportes"
    titulo="Reportes y estadísticas"
    bajada="Seguimiento de pedidos, autorizaciones y entregas del Servicio de Alimentación."
  />

  <section class="tarjeta panel-filtros" aria-label="Filtros del reporte">
    <div class="panel-titulo">
      <div>
        <h2>Período y filtros</h2>
        <p>Elegí el intervalo y los criterios para actualizar los indicadores.</p>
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
    <article class="tarjeta tarjeta-grafico grafico-tendencia">
      <div class="cabecera-grafico">
        <div>
          <span class="sobrelinea">Evolución</span>
          <h2>Pedidos, autorizaciones y entregas</h2>
        </div>
        <button type="button" class="boton boton-fantasma boton-tabla" :aria-pressed="vistaTabla" @click="vistaTabla = !vistaTabla">
          <IconoLinea nombre="tabla" :tamano="16" />
          {{ vistaTabla ? 'Ver gráfico' : 'Ver como tabla' }}
        </button>
      </div>

      <div v-if="cargando" class="estado estado-cargando" aria-busy="true">
        <span class="girando" aria-hidden="true"></span> Actualizando gráficos…
      </div>
      <div v-else-if="errorCarga" class="estado estado-grafico">
        <h3>No se pudieron cargar los reportes</h3>
        <p>Revisá la conexión e intentá de nuevo.</p>
        <button type="button" class="boton boton-secundario" @click="cargarPagina">Reintentar</button>
      </div>
      <div v-else-if="filasGrafico.length === 0" class="estado estado-grafico">
        <h3>No hay resultados para estos filtros</h3>
        <p>Probá con otro período o quitá alguno de los filtros.</p>
      </div>
      <div v-else-if="vistaTabla" class="desplazable tabla-contenedor">
        <table class="tabla-reportes">
          <thead><tr>
            <th scope="col">Agrupación</th><th scope="col">Pedidas</th><th scope="col">Autorizadas</th>
            <th scope="col">Entregadas</th><th scope="col">Regulares</th><th scope="col">Excepciones</th><th scope="col">Sin autorizar</th>
          </tr></thead>
          <tbody><tr v-for="fila in filasGrafico" :key="fila.agrupacion">
            <th scope="row">{{ nombreAgrupacion(fila.agrupacion) }}</th>
            <td class="numeros">{{ fila.pedidas.toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ fila.autorizadas.toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ fila.entregadas.toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ fila.regulares.toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ fila.excepciones.toLocaleString('es-AR') }}</td>
            <td class="numeros">{{ fila.diferencia.toLocaleString('es-AR') }}</td>
          </tr></tbody>
        </table>
      </div>
      <div v-else class="grafico-svg-contenedor">
        <svg class="grafico-svg" :viewBox="`0 0 ${datosGrafico.ancho} ${datosGrafico.alto}`" role="img" aria-label="Evolución de pedidos, autorizaciones y entregas">
          <g v-for="(guia, indice) in datosGrafico.guias" :key="indice">
            <line :x1="datosGrafico.izquierda" :x2="datosGrafico.ancho - 18" :y1="guia.y" :y2="guia.y" class="linea-guia" />
            <text :x="datosGrafico.izquierda - 10" :y="guia.y + 4" class="texto-eje" text-anchor="end">{{ guia.valor }}</text>
          </g>
          <line :x1="datosGrafico.izquierda" :x2="datosGrafico.ancho - 18" :y1="datosGrafico.alto - 42" :y2="datosGrafico.alto - 42" class="linea-eje" />
          <g v-for="(etiqueta, indice) in datosGrafico.etiquetas" :key="indice">
            <text v-if="etiqueta.mostrar" :x="etiqueta.x" :y="datosGrafico.alto - 14" class="texto-eje etiqueta-eje" text-anchor="middle">{{ etiqueta.texto }}</text>
          </g>
          <g v-for="serie in datosGrafico.series" :key="serie.id">
            <polyline :points="serie.puntos" :class="['linea-serie', serie.clase]" pathLength="1" />
            <circle v-for="punto in serie.valores" :key="`${serie.id}-${punto.agrupacion}`" :cx="punto.x" :cy="punto.y" r="4.5" :class="['punto-serie', serie.clase]">
              <title>{{ serie.nombre }} · {{ punto.agrupacion }}: {{ punto.valor }}</title>
            </circle>
          </g>
        </svg>
        <div class="leyenda-grafico" aria-label="Series del gráfico">
          <span class="leyenda-item"><i class="leyenda-pedidas"></i> Pedidas</span>
          <span class="leyenda-item"><i class="leyenda-autorizadas"></i> Autorizadas</span>
          <span class="leyenda-item"><i class="leyenda-entregadas"></i> Entregadas</span>
        </div>
      </div>
      <footer class="pie-grafico">
        <span>{{ cantidadGrupos }} {{ cantidadGrupos === 1 ? 'grupo' : 'grupos' }} · por {{ AGRUPACIONES.find((item) => item.id === filtrosAplicados.agrupar_por)?.nombre.toLowerCase() }}</span>
        <span v-if="filtrosAplicados.fecha_desde && filtrosAplicados.fecha_hasta">{{ filtrosAplicados.fecha_desde }} — {{ filtrosAplicados.fecha_hasta }}</span>
        <span v-else>Todo el período disponible</span>
      </footer>
    </article>

    <article class="tarjeta tarjeta-grafico grafico-menus">
      <div class="cabecera-grafico">
        <div>
          <span class="sobrelinea">Distribución</span>
          <h2>Solicitudes por menú</h2>
        </div>
        <span class="conteo-resultados">{{ distribucionMenus.length }} menús</span>
      </div>
      <div v-if="cargando" class="estado-cargando estado-menus"><span class="girando" aria-hidden="true"></span> Cargando…</div>
      <div v-else-if="distribucionMenus.length === 0" class="estado estado-menus">
        <p>No hay datos de menús para mostrar.</p>
      </div>
      <div v-else class="grafico-menu-contenedor">
        <svg class="grafico-menu-svg" :viewBox="`0 0 ${datosDistribucionMenus.ancho} ${datosDistribucionMenus.alto}`" role="img" aria-label="Distribución de solicitudes por menú">
          <g v-for="menu in datosDistribucionMenus.filas" :key="menu.id">
            <text x="8" :y="menu.y + 8" class="texto-menu-svg">{{ menu.nombre }}</text>
            <rect x="140" :y="menu.y + 18" width="220" height="11" rx="5.5" class="pista-menu-svg" />
            <rect x="140" :y="menu.y + 18" :width="menu.anchoBarra" height="11" rx="5.5" :class="['barra-menu-svg', `menu-${menu.clase}`]" />
            <text x="374" :y="menu.y + 8" class="valor-menu-svg numeros" text-anchor="end">{{ menu.total.toLocaleString('es-AR') }}</text>
            <title>{{ menu.nombre }}: {{ menu.total }} solicitudes</title>
          </g>
        </svg>
      </div>
      <footer class="pie-grafico">Distribución según los menús disponibles y los filtros aplicados.</footer>
    </article>
  </section>

  <section class="tarjeta panel-csv" aria-label="Exportar reporte CSV">
    <div class="cabecera-csv">
      <div>
        <span class="sobrelinea">Datos exportables</span>
        <h2>Vista previa del CSV</h2>
        <p>La exportación requiere un rango de fechas completo.</p>
      </div>
      <div class="acciones-csv">
        <div class="control selector-csv">
          <select id="tipo-csv" v-model="tipoCsv" aria-label="Tipo de reporte para el CSV" @change="vistaPreviaVisible = false">
            <option value="pedidos">Solicitudes</option>
            <option value="autorizaciones">Autorizaciones</option>
            <option value="entregas">Entregas</option>
          </select>
        </div>
        <button type="button" class="boton boton-secundario" :disabled="cargandoCsv" @click="alternarVistaPrevia">
          <IconoLinea nombre="buscar" :tamano="16" />
          {{ cargandoCsv ? 'Cargando…' : vistaPreviaVisible ? 'Ocultar vista previa' : 'Vista previa' }}
        </button>
        <button type="button" class="boton boton-primario" :disabled="descargando" @click="exportarCsv">
          <IconoLinea nombre="descargar" :tamano="16" />
          {{ descargando ? 'Preparando CSV…' : 'Descargar CSV' }}
        </button>
      </div>
    </div>
    <pre v-if="vistaPreviaVisible" class="vista-previa-csv">{{ vistaPreviaCsv }}</pre>
  </section>
</template>

<style scoped>
.panel-filtros,
.tarjeta-grafico,
.panel-csv {
  border: 1px solid color-mix(in srgb, var(--borde) 70%, transparent);
}

.panel-filtros {
  margin-bottom: 18px;
  padding: 22px;
}

.panel-titulo,
.cabecera-grafico,
.cabecera-csv {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.panel-titulo { margin-bottom: 18px; }
.panel-titulo h2,
.cabecera-grafico h2,
.cabecera-csv h2 { margin: 0; font-size: 1.08rem; }
.panel-titulo p,
.cabecera-csv p { margin: 5px 0 0; color: var(--texto-suave); font-size: .88rem; }
.etiqueta-filtros,
.conteo-resultados { display: inline-flex; align-items: center; gap: 7px; color: var(--texto-suave); font-size: .82rem; font-weight: 600; white-space: nowrap; }
.formulario-filtros { display: grid; grid-template-columns: repeat(4, minmax(130px, 1fr)); align-items: end; gap: 14px; }
.campo { min-width: 0; }
.campo label { font-size: .82rem; }
.control { min-width: 0; }
.control input,
.control select { font-size: .9rem; }
.campo-agrupacion { grid-column: span 2; }
.boton-aplicar { min-height: 44px; }
.boton-aplicar { display: inline-flex; align-items: center; justify-content: center; gap: 8px; }
.mensaje-filtros { margin-top: 14px; }

/* Las cinco tarjetas usan el color de la serie en el degradé y el anillo decorativo. */
.indicadores { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-bottom: 18px; }
.indicador {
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
}
.indicador::after {
  position: absolute;
  top: -38px;
  right: -34px;
  width: 92px;
  height: 92px;
  content: '';
  border: 12px solid color-mix(in srgb, var(--indicador-k) 16%, transparent);
  border-radius: 50%;
  pointer-events: none;
}
.indicador-etiqueta { display: inline-flex; align-items: center; gap: 8px; color: var(--texto-suave); font-size: .82rem; font-weight: 640; }
.indicador-etiqueta i { width: 10px; height: 10px; flex: none; background: var(--indicador-k); border-radius: 3px; }
.indicador-valor { z-index: 1; max-width: 120%; font-size: clamp(1.65rem, 2.5vw, 2.15rem); font-weight: 750; line-height: 1.15; }
.indicador-detalle { color: var(--texto-tenue); font-size: .8rem; }

/* Gráficos comparativos, dos columnas en escritorio y una en pantallas chicas. */
.panel-graficos { display: grid; grid-template-columns: minmax(0, 1.55fr) minmax(270px, 1fr); gap: 16px; margin-bottom: 18px; }
.tarjeta-grafico { min-width: 0; padding: 20px; border-radius: var(--radio); }
.cabecera-grafico { min-height: 48px; align-items: center; margin-bottom: 14px; }
.sobrelinea { display: block; margin-bottom: 3px; color: var(--datos); font-size: .72rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; }
.boton-tabla { display: inline-flex; align-items: center; gap: 6px; min-height: 36px; padding: 7px 10px; font-size: .8rem; white-space: nowrap; }
.grafico-svg-contenedor { min-width: 0; }
.grafico-svg { display: block; width: 100%; min-height: 230px; overflow: visible; }
.linea-guia { stroke: var(--borde); stroke-width: 1; }
.linea-eje { stroke: var(--borde-fuerte, var(--borde)); stroke-width: 1.2; }
.texto-eje { fill: var(--texto-tenue); font-family: var(--fuente); font-size: 11.5px; }
.etiqueta-eje { font-size: 10.5px; }
.grafico-svg .linea-serie { fill: none; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1; stroke-dashoffset: 1; animation: dibujar-linea 1.4s ease forwards; }
.punto-serie { stroke: var(--superficie); stroke-width: 2.5; }
.serie-pedidas { stroke: var(--graf-pedidas); fill: var(--graf-pedidas); }
.serie-autorizadas { stroke: var(--graf-autorizadas); fill: var(--graf-autorizadas); }
.serie-entregadas { stroke: var(--graf-entregadas); fill: var(--graf-entregadas); }
@keyframes dibujar-linea { to { stroke-dashoffset: 0; } }
.leyenda-grafico { display: flex; flex-wrap: wrap; justify-content: center; gap: 14px; margin: 0 0 10px; }
.leyenda-item { display: inline-flex; align-items: center; gap: 6px; color: var(--texto-suave); font-size: .76rem; }
.leyenda-item i { width: 11px; height: 11px; border-radius: 3px; }
.leyenda-pedidas { background: var(--graf-pedidas); }
.leyenda-autorizadas { background: var(--graf-autorizadas); }
.leyenda-entregadas { background: var(--graf-entregadas); }
.pie-grafico { display: flex; justify-content: space-between; gap: 10px; padding-top: 10px; color: var(--texto-tenue); border-top: 1px solid var(--borde); font-size: .75rem; }
.estado { display: flex; min-height: 190px; flex-direction: column; align-items: center; justify-content: center; padding: 20px 12px; text-align: center; }
.estado h3 { margin: 0 0 5px; font-size: .95rem; }
.estado p { margin: 0; color: var(--texto-suave); font-size: .84rem; }
.estado-grafico { min-height: 270px; }
.estado-grafico .boton { margin-top: 12px; }
.estado-cargando { display: flex; align-items: center; justify-content: center; gap: 9px; min-height: 180px; color: var(--texto-suave); font-size: .86rem; }
.girando { width: 17px; height: 17px; border: 2px solid var(--borde); border-top-color: var(--datos); border-radius: 50%; animation: girar .7s linear infinite; }
@keyframes girar { to { transform: rotate(360deg); } }

/* Distribución SVG por menú, con los colores institucionales de las categorías. */
.grafico-menu-svg { display: block; width: 100%; min-height: 220px; overflow: visible; }
.texto-menu-svg,
.valor-menu-svg { fill: var(--texto-suave); font-family: var(--fuente); font-size: 12px; }
.valor-menu-svg { fill: var(--texto); font-weight: 700; }
.pista-menu-svg { fill: var(--superficie-suave); }
.barra-menu-svg { transform-box: fill-box; transform-origin: left center; animation: crecer-barra .8s ease both; }
@keyframes crecer-barra { from { transform: scaleX(0); } }
.menu-general { fill: var(--texto-tenue); }
.menu-vegetariano { fill: var(--vegetariano); }
.menu-celiaco { fill: var(--celiaco); }
.estado-menus { min-height: 220px; color: var(--texto-suave); font-size: .84rem; }

/* Tabla equivalente a la vista del gráfico. */
.tabla-contenedor { max-height: 365px; overflow: auto; }
.desplazable { width: 100%; overflow-x: auto; }
.tabla-reportes { width: 100%; border-collapse: separate; border-spacing: 0; text-align: left; font-size: .8rem; }
.tabla-reportes th,
.tabla-reportes td { padding: 11px 12px; border-bottom: 1px solid var(--borde); white-space: nowrap; }
.tabla-reportes thead th { position: sticky; top: 0; color: var(--encabezado-tabla-texto, var(--superficie)); background: var(--encabezado-tabla, var(--marino)); font-weight: 650; }
.tabla-reportes tbody th { font-weight: 650; }
.tabla-reportes td { color: var(--texto-suave); text-align: right; }
.tabla-reportes tbody tr:last-child > * { border-bottom: 0; }

/* Exportación y vista previa CSV. */
.panel-csv { padding: 20px; }
.cabecera-csv { align-items: center; }
.acciones-csv { display: flex; align-items: center; justify-content: flex-end; gap: 8px; }
.acciones-csv .boton { display: inline-flex; align-items: center; justify-content: center; gap: 7px; min-height: 42px; padding: 8px 12px; font-size: .82rem; white-space: nowrap; }
.selector-csv { min-width: 155px; }
.selector-csv select { min-width: 0; }
.vista-previa-csv { max-height: 300px; margin: 18px 0 0; padding: 14px 16px; overflow: auto; color: var(--texto-suave); background: var(--superficie-suave); border: 1px solid var(--borde); border-radius: var(--radio-chico); font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: .78rem; line-height: 1.65; white-space: pre; }

@media (max-width: 1180px) {
  .indicadores { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .panel-graficos { grid-template-columns: 1fr; }
}
@media (max-width: 760px) {
  .formulario-filtros { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .campo-agrupacion { grid-column: span 2; }
}
@media (max-width: 600px) {
  .panel-filtros,
  .tarjeta-grafico,
  .panel-csv { padding: 16px; }
  .indicadores { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
  .indicador { min-height: 120px; padding: 13px 12px; }
  .indicador::after { top: -46px; right: -45px; }
  .indicador-valor { font-size: 1.6rem; }
  .indicador-detalle { font-size: .72rem; }
  .cabecera-grafico { align-items: flex-start; }
  .boton-tabla { padding: 7px; }
  .boton-tabla :deep(svg) { display: none; }
  .grafico-svg { min-height: 190px; }
  .cabecera-csv { flex-direction: column; align-items: stretch; }
  .acciones-csv { display: grid; grid-template-columns: 1fr 1fr; }
  .selector-csv { grid-column: span 2; }
  .acciones-csv .boton { padding: 8px; font-size: .75rem; }
  .pie-grafico { flex-direction: column; gap: 3px; }
}
@media (prefers-reduced-motion: reduce) {
  .girando { animation-duration: 2s; }
  .grafico-svg .linea-serie { animation: none; stroke-dashoffset: 0; }
  .barra-menu { animation: none; }
}
</style>
