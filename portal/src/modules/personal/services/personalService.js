// Se va a comunicar con Flask.


import cliente from '@/api/cliente'


/**
 * Obtiene todas las páginas del personal fijo activo de un sector.
 *
 * Flask pagina los resultados y devuelve { data, pagina, paginas, total }.
 * El endpoint específico del sector ya filtra por activo=True y el backend
 * verifica que un Jefe de Servicio solo consulte su propio sector.
 *
 * @param {number|string} sectorId ID del sector del usuario autenticado.
 * @returns {Promise<Array>} Personal fijo activo del sector.
 */

export async function obtenerPersonalActivoDelSector(sectorId) {
    if(sectorId === null || sectorId === undefined) {
        throw new Error('El usuario autenticado no tiene un sector asociado.')
    }

    // Obtengo la primera página.
    const primeraRespuesta = await cliente.get(`/sectores/${sectorId}/personal`, {
        params: { pagina: 1 },
    })

    const primeraPagina = primeraRespuesta.data
    const personas = [...(primeraPagina.data ?? [])]
    // Leo cuántas páginas existen en total. Si es 1 o menos, devuelvo la lista de personas.
    const totalPaginas = Number(primeraPagina.paginas ?? 1)

    if (totalPaginas <= 1) return personas

    // Consulto las páginas restantes.
    const respuestasRestantes = await Promise.all(
        Array.from({ length: totalPaginas - 1 }, (_, indice) =>
          cliente.get(`/sectores/${sectorId}/personal`, {
            params: { pagina: indice + 2 },
          }),
        ),
    )

    // Y lo voy agregando a personas (uno todos los rts en un único array).
    for(const respuesta of respuestasRestantes) {
        personas.push(...(respuesta.data.data ?? []))
    }
    
    return personas
}


/**
 * Obtiene el catálogo de menús para traducir menu_id al nombre visible.
 * El endpoint devuelve { data: [{ id, nombre, descripcion }] }.
 *
 * @returns {Promise<Array>} Catálogo de menús.
 */

// Porque el endpoint del personal ret menu_id, no el nombre del menú. Y necesito relacionar ese id con el nomrbe correcto.
export async function obtenerTiposDeMenu() {
    const { data } = await cliente.get('/personal/menus')
    return data.data ?? []
}