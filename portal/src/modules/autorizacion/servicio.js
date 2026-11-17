import cliente from '@/api/cliente'
import { listarSectores, listarTiposComida, listarMenus } from '@/api/catalogos'

/*
 * Saca los filtros vacíos ('', null o undefined) para no mandarlos en la URL.
 * El listado de autorizaciones responde 400 si recibe, por ejemplo, sector=''.
 */
function sinVacios(filtros) {
    return Object.fromEntries(filtros).filter(([, valor]) => valor !== '' && valor !== null && valor !== undefined)
}

export async function listarPedidos(filtros = {}){
    const { data } = await cliente.get('/authorizations', {params: sinVacios(filtros)})
    return data
}

export async function obtenerPedido(id) {
    const { data } = await cliente.get(`/authorizations/${id}`)
    return data
}

export async function autorizarPedido(id, solicitudes, ultimaModificacion){
    const { data } = await cliente.put(`/authorizations/${id}`, {ultima_modificacion: ultimaModificacion, solicitudes: solicitudes, })
    return data
}

export async function rechazarPedido(id, motivo) {
    const { data } = await cliente.post(`/authorizations/${id}/reject`, { motivo_rechazo: motivo})
    return data
}

export async function listarFechasConPedidos(filtros = {}) {
    const { data } = await cliente.get('/authorization-dates', { params: { estado: 'todos' } })
    return data.data
}