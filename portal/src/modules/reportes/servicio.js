import cliente from '@/api/cliente'

const RUTAS_RESUMEN = {
  pedidos: '/summaries/requests',
  autorizaciones: '/summaries/authorizations',
  entregas: '/summaries/deliveries',
}

export async function obtenerResumen(tipo, filtros) {
  const { data } = await cliente.get(RUTAS_RESUMEN[tipo], { params: filtros })
  return data.resumen
}

export async function obtenerReportes(filtros) {
  const tipos = Object.keys(RUTAS_RESUMEN)
  const resultados = await Promise.all(
    tipos.map(async (tipo) => [tipo, await obtenerResumen(tipo, filtros)]),
  )
  return Object.fromEntries(resultados)
}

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

export async function obtenerDistribucionPorSector(filtros) {
  return obtenerResumen('pedidos', filtros)
}

export async function obtenerEvolucionPeriodo(filtros, agruparPor, agrupacionSeleccionada) {
  const params = { ...filtros, agrupar_por: agruparPor }
  if (agrupacionSeleccionada) {
    params.agrupar_por = agrupacionSeleccionada
    params.periodo_por = agruparPor
  }
  const { data } = await cliente.get(RUTAS_RESUMEN.pedidos, { params })
  return data.resumen
}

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
