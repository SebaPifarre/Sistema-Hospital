// Este archivo se va a comunicar con Flask.
export async function obtenerPersonalSector(sectorId, pagina = 1) {
    const rta = await fetch('/api/sectores/${sectorId}/personal?pagina=${pagina}') // Este endpoint devuelve el perosnal activo del sector.

    if(!rta.ok) {
        throw new Error('Error al obtener el personal del sector')
    }

    return await rta.json()
}