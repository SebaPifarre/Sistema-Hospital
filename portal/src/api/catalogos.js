import cliente from '@/api/cliente'

export async function listarSectores({ incluirInactivos = false } = {}) {
    const { data } = await cliente.get('/sectors', { params: incluirInactivos ? { estado: 'todos' } : {} })
    return data.data 
}

export async function listarTiposComida() {
    const { data } = await cliente.get('/authorized-meals/tipos-comida')
    return data // [{ id, nombre }]
}

export async function listarMenus() {
    const { data } = await cliente.get('/personal/menus')
    return data.data // [{ id, nombre, descripcion }]
}