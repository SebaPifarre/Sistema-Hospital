import cliente from '@/api/cliente'
import { useAuthStore } from '@/stores/auth'
import { ROLES } from '@/utils/roles'

export async function listarSectores({ incluirInactivos = false } = {}) {
    const { data } = await cliente.get('/sectors', { params: incluirInactivos ? { estado: 'todos' } : {} })
    return data.data 
}

export async function listarTiposComida() {
    const ruta =
        useAuthStore().usuario?.rol === ROLES.JEFE_SERVICIO
            ? '/requests/tipos-comida'
            : '/authorized-meals/tipos-comida'
    const { data } = await cliente.get(ruta)
    return data // [{ id, nombre }]
}

export async function listarMenus() {
    const { data } = await cliente.get('/personal/menus')
    return data.data // [{ id, nombre, descripcion }]
}