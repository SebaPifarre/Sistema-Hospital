// Este archivo se va a comunicar con Flask.
export async function obtenerPersonalSector(sectorId, pagina = 1) {
    const url = `/api/sectores/${sectorId}/personal?pagina=${pagina}`

    console.log("Estoy ejecutando personalApi.js")
    console.log("URL:", url)

    const rta = await fetch(url)
    if(!rta.ok) {
        throw new Error('Error al obtener el personal del sector')
    }

    return await rta.json()
}