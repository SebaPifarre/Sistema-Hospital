import cliente from '@/api/cliente'

export async function listarCuposPorSector(filtros = {}){
    const { data } = await cliente.get('/quotas/by-sector', { params: filtros })
    return data
}

export async function crearCupo(cupo) {
    const { data } = await cliente.post('/quotas', cupo)
    return data.data
}

export async function modificarCupo(id, cupo) {
    const { data } = await cliente.put(`/quotas/${id}`, cupo)
    return data.data
}