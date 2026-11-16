// Se va a comunicar con Flask.


import cliente from '@/api/cliente'

/**
 * Obtiene el personal fijo activo de un sector.
 * Permite buscar por nombre, apellido o DNI.
 *
 * @param {number|string} sectorId ID del sector.
 * @param {string} busqueda Texto ingresado en el buscador.
 * @returns {Promise<Array>} Personal encontrado.
 */
export async function obtenerPersonalActivoDelSector(sectorId, busqueda = '') {
    if(sectorId === null || sectorId === undefined) {
        throw new Error('El usuario autenticado no tiene un sector asociado.')
    }

    const termino = busqueda.trim()
    
    // Si el término contiene solamente números, buscamos por DNI.
    // En caso contrario, buscamos por nombre o apellido.
    const filtros = termino
        ? /^\d+$/.test(termino) // Esta expresión comprueba que la cadena tenga 1 o + dígitos.
            ? { dni: termino }
            : { texto: termino }
        : {} // Si termino está vacío queda {}

    // Obtengo la primera página.
    const primeraRespuesta = await cliente.get(`/sectores/${sectorId}/personal`, {
        params: { pagina: 1, ...filtros },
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
            params: { pagina: indice + 2, ...filtros },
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

/**
 * Obtiene los datos completos de una persona por su ID.
 *
 * @param {number} personaId ID de la persona.
 * @returns {Promise<Object>} Datos de la persona.
 */
export async function obtenerPersonaPorId(personaId) {
    const { data } = await cliente.get(`/personal/${personaId}`) // Petición a GET /api/personal/{id}, el back ret los datos de esa persona
    return data.data
}

/**
 * Modifica los datos de una persona.
 *
 * @param {number} personaId ID de la persona.
 * @param {Object} datos Datos modificados.
 * @returns {Promise<Object>} Persona actualizada.
 */
export async function editarPersona(personaId, datos) {
    const { data } = await cliente.put(`/personal/${personaId}`, datos)
    return data.data
}


/**
 * Obtiene el catálogo de tipos de personal disponibles.
 *
 * @returns {Promise<Array>} Lista de tipos de personal
 * con sus respectivos identificadores y nombres.
 */
export async function obtenerTiposDePersonal() {
  const { data } = await cliente.get('/personal/tipos')
  return data.data
}


/**
 * Envía los datos del formulario mediante un POST y devuelve la persona creada.
 * El objeto que envía al backend tiene la estructura (los valores de los campos son ilustrativos): 
     {
        nombre: 'Ana',
        apellido: 'Martínez',
        dni: '40111222',
        id_tipo_personal: 1,
        menu_id: 1
    }
 */
export async function crearPersona(datos) {
  const { data } = await cliente.post('/personal', datos)
  return data.data
}


/**
 * Solicita la eliminación de una persona.
 *
 * El backend determina si corresponde eliminarla lógicamente
 * o desactivarla, según sus registros históricos asociados.
 *
 * @param {number} personaId - Identificador de la persona.
 * @returns {Promise<void>} Promesa que se resuelve cuando finaliza la operación.
 */
export async function eliminarPersona(personaId) {
  await cliente.delete(`/personal/${personaId}`)
}