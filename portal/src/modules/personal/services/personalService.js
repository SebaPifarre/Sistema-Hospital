// Se va a comunicar con Flask.

/**
 Recibir sectorId
 Consultar GET /api/sectores/{sectorId}/personal
 Leer la cant total de páginas
 Si hay más págians solicitarlas
 Devolver una única lista con todas las personas.
 */

import cliente from '@/api/cliente'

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

export async function obtenerTiposDeMenu() {
    const { data } = await cliente.get('/personal/menus')
    return data.data ?? []
}