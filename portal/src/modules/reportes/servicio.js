import cliente from '@/api/cliente'

/** Endpoints de resumen asociados a los tipos de reporte disponibles. */
const RUTAS_RESUMEN = {
  pedidos: '/summaries/requests',
  autorizaciones: '/summaries/authorizations',
  entregas: '/summaries/deliveries',
}

/**
 * Obtiene las filas agrupadas de un resumen.
 *
 * @param {'pedidos'|'autorizaciones'|'entregas'} tipo Tipo de resumen solicitado.
 * @param {object} filtros Filtros del reporte que se envían como parámetros de consulta.
 * @returns {Promise<Array<object>>} Filas del resumen devueltas por la API.
 */
export async function obtenerResumen(tipo, filtros) {
  const { data } = await cliente.get(RUTAS_RESUMEN[tipo], { params: filtros })
  return data.resumen
}

/**
 * Carga en paralelo los resúmenes de pedidos, autorizaciones y entregas.
 *
 * @param {object} filtros Filtros que se aplican a los tres resúmenes.
 * @returns {Promise<{pedidos: Array<object>, autorizaciones: Array<object>, entregas: Array<object>}>}
 * Resúmenes indexados por tipo.
 */
export async function obtenerReportes(filtros) {
  const tipos = Object.keys(RUTAS_RESUMEN)
  const resultados = await Promise.all(
    tipos.map(async (tipo) => [tipo, await obtenerResumen(tipo, filtros)]),
  )
  return Object.fromEntries(resultados)
}

/**
 * Calcula la cantidad total de pedidos para cada menú consultando el resumen de pedidos.
 *
 * @param {Array<{id: number, nombre?: string}>} menus Menús disponibles para mostrar.
 * @param {object} filtros Filtros compartidos del reporte; cada consulta agrega el menú correspondiente.
 * @returns {Promise<Array<object>>} Menús con el total de pedidos calculado a partir de las filas agrupadas.
 */
export async function obtenerDistribucionPorMenu(menus, filtros) {
  return Promise.all(
    menus.map(async (menu) => {
      const filas = await obtenerResumen('pedidos', { ...filtros, tipo_menu: menu.id })
      return {
        ...menu,
        total: filas.reduce((suma, fila) => suma + Number(fila.total ?? 0), 0),
      }
    }),
  )
}

/**
 * Obtiene las filas del resumen de pedidos para mostrar la distribución por sector.
 *
 * @param {object} filtros Filtros del reporte, incluida la agrupación por sector.
 * @returns {Promise<Array<object>>} Filas agrupadas por sector.
 */
export async function obtenerDistribucionPorSector(filtros) {
  return obtenerResumen('pedidos', filtros)
}

/**
 * Obtiene la evolución de pedidos según el período y la agrupación elegidos.
 *
 * Si se indica `agrupacionSeleccionada`, `agruparPor` se usa como período temporal
 * y `agrupacionSeleccionada` como dimensión de las series.
 *
 * @param {object} filtros Filtros del reporte y del período seleccionado.
 * @param {'dia'|'semana'|'mes'|string} agruparPor Período temporal o agrupación elegida.
 * @param {string} [agrupacionSeleccionada] Dimensión opcional de las series, por ejemplo sector o menú.
 * @returns {Promise<Array<object>>} Filas con el período, la agrupación y el total.
 */
export async function obtenerEvolucionPeriodo(filtros, agruparPor, agrupacionSeleccionada) {
  const params = { ...filtros, agrupar_por: agruparPor }
  if (agrupacionSeleccionada) {
    params.agrupar_por = agrupacionSeleccionada
    params.periodo_por = agruparPor
  }
  const { data } = await cliente.get(RUTAS_RESUMEN.pedidos, { params })
  return data.resumen
}

/**
 * Descarga como archivo el CSV del tipo de resumen seleccionado.
 *
 * @param {'pedidos'|'autorizaciones'|'entregas'} tipo Tipo de resumen a exportar.
 * @param {object} filtros Filtros que se envían junto con `formato=csv`.
 * @returns {Promise<void>} Se resuelve cuando se inicia la descarga en el navegador.
 */
export async function descargarResumen(tipo, filtros) {
  const { data } = await cliente.get(RUTAS_RESUMEN[tipo], {
    params: { ...filtros, formato: 'csv' },
    responseType: 'blob',
  })

  const url = URL.createObjectURL(data)
  const enlace = document.createElement('a')
  enlace.href = url
  enlace.download = `resumen_${tipo}.csv`
  document.body.append(enlace)
  enlace.click()
  enlace.remove()
  window.setTimeout(() => URL.revokeObjectURL(url), 1000)
}

/**
 * Carga los catálogos necesarios para completar los filtros de reportes.
 *
 * @returns {Promise<{sectores: Array<object>, comidas: Array<object>, menus: Array<object>}>}
 * Opciones disponibles para los filtros de sector, comida y menú.
 */
export async function obtenerFiltrosDisponibles() {
  const [sectores, comidas, menus] = await Promise.all([
    cliente.get('/authorized-meals/sectores'),
    cliente.get('/authorized-meals/tipos-comida'),
    cliente.get('/personal/menus'),
  ])

  return {
    sectores: sectores.data,
    comidas: comidas.data,
    menus: menus.data.data,
  }
}
