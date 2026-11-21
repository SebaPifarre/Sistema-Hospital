/**
 * Llamadas a la API de autorizaciones (Servicio de Alimentación).
 *
 * Cada función devuelve directamente lo útil de la respuesta. Los errores ya llegan con la
 * forma { status, detalle, campo } de @/api/cliente, que además muestra el aviso.
 * Las listas para los filtros (sectores, comidas, menús) están en @/api/catalogos.
 */
import cliente from '@/api/cliente'

/**
 * Saca los filtros vacíos ('', null o undefined) para no mandarlos en la URL.
 * El listado de autorizaciones responde 400 si recibe, por ejemplo, sector=''.
 */
function sinVacios(filtros) {
    return Object.fromEntries(
        Object.entries(filtros).filter(
            ([, valor]) => valor !== '' && valor !== null && valor !== undefined,
        ),
    )
}

/**
 * Pedidos de un rango de fechas, con filtros y paginados.
 *
 * @param {object} filtros - fecha_inicio, fecha_fin, estado, sector, tipo_comida, tipo_menu, condicion, pagina.
 * @returns {Promise<{pedidos: Array, pagina_actual: number, total_paginas: number, total_pedidos: number}>}
 */
export async function listarPedidos(filtros = {}) {
    const { data } = await cliente.get('/authorizations', { params: sinVacios(filtros) })
    return data
}

export async function listarTodosLosPedidos(filtros = {}) {
    const primera = await listarPedidos({ ...filtros, pagina: 1 })
    const resto = await Promise.all(
        Array.from({ length: Math.max(primera.total_paginas - 1, 0) }, (_, i) =>
            listarPedidos({ ...filtros, pagina: i + 2 }),
        ),
    )
    return [primera, ...resto].flatMap((respuesta) => respuesta.pedidos)
}

/**
 * Detalle de un pedido: sus solicitudes, cantidades, ultima_modificacion y si se puede editar.
 *
 * @param {number} id - pedido_id.
 */
export async function obtenerPedido(id) {
    const { data } = await cliente.get(`/authorizations/${id}`)
    return data
}

/**
 * Autoriza (o corrige) un pedido.
 *
 * @param {number} id - pedido_id.
 * @param {{solicitud_id: number, autorizada: boolean}[]} solicitudes - todas las solicitudes del pedido.
 * @param {string} ultimaModificacion - el texto tal cual vino en obtenerPedido (si no coincide, la API da 409).
 */
export async function autorizarPedido(id, solicitudes, ultimaModificacion) {
    const { data } = await cliente.put(`/authorizations/${id}`, {
        ultima_modificacion: ultimaModificacion,
        solicitudes,
    })
    return data
}

/**
 * Rechaza un pedido entero. El motivo es obligatorio (hasta 500 caracteres).
 *
 * @param {number} id - pedido_id.
 * @param {string} motivo
 */
export async function rechazarPedido(id, motivo) {
    const { data } = await cliente.post(`/authorizations/${id}/reject`, { motivo_rechazo: motivo })
    return data
}

/**
 * Días de un rango que tienen pedidos, con cuántos hay en cada estado.
 *
 * @param {object} filtros - fecha_inicio y fecha_fin (obligatorias), sector y estado.
 * @returns {Promise<{fecha: string, pendientes: number, autorizados: number, rechazados: number}[]>}
 */
export async function listarFechasConPedidos(filtros = {}) {
    const { data } = await cliente.get('/authorization-dates', { params: sinVacios(filtros) })
    return data.data
}

export async function listarResidentesActivos() {
    const { data: tipos } = await cliente.get('/personal/tipos')
    const residente = tipos.data.find((tipo) => tipo.nombre.trim().toLowerCase() === 'residente')
    if (!residente) return []
    const filtros = { tipo: residente.id, estado: 'activo' }
    const primera = await cliente.get('/personal', { params: { ...filtros, pagina: 1 } })
    const resto = await Promise.all(
        Array.from({ length: Math.max(primera.data.paginas - 1, 0) }, (_, i) =>
            cliente.get('/personal', { params: { ...filtros, pagina: i + 2 } }),
        ),
    )
    return [primera, ...resto].flatMap((respuesta) => respuesta.data.data)
}

export async function listarAlmuerzosAsignados(desde, hasta) {
    const pedidos = await listarTodosLosPedidos({ fecha_inicio: desde, fecha_fin: hasta })
    return new Set(
        pedidos
            .flatMap((pedido) => pedido.solicitudes)
            .filter((s) => s.tipo_comida.toLowerCase() === 'almuerzo')
            .map((s) => `${s.id_personal}|${s.fecha_para_retiro.slice(0, 10)}`),
    )
}

export async function generarAlmuerzosResidentes(fechaInicio, fechaFin, excluir) {
    const { data } = await cliente.post('/resident-lunches', {
        fecha_inicio: fechaInicio,
        fecha_fin: fechaFin,
        excluir,
    })
    return data
}

async function descargarCsv(ruta, filtros, nombreArchivo) {
    const { data } = await cliente.get(ruta, {
        params: { ...sinVacios(filtros), formato: 'csv' },
        responseType: 'blob',
    })
    const enlace = document.createElement('a')
    enlace.href = URL.createObjectURL(data)
    enlace.download = nombreArchivo
    enlace.click()
    URL.revokeObjectURL(enlace.href)
}

export function exportarPersonasAutorizadas(filtros) {
    return descargarCsv(
        '/authorized-meals',
        filtros,
        `personas-autorizadas_${filtros.fecha_desde}_${filtros.fecha_hasta}.csv`,
    )
}

export function exportarTotalesPorSector(filtros) {
    const condicion = { regular: 'regulares', excepcion: 'excepciones' }[filtros.condicion]
    return descargarCsv(
        '/summaries/authorizations',
        { ...filtros, condicion, agrupar_por: 'sector' },
        `totales-por-sector_${filtros.fecha_desde}_${filtros.fecha_hasta}.csv`,
    )
}
