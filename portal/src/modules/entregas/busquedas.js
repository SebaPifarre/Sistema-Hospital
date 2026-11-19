/**
 * Búsquedas del kiosco: personas con comidas autorizadas para hoy.
 *
 * Arman las consultas a GET /authorized-meals y agrupan las filas (una por comida
 * autorizada) en una persona con todas sus comidas. Los errores llegan con la forma
 * { status, detalle, campo, errores } de @/api/cliente.
 */
import { hoyLocal } from '@/utils/fechas'
import {
  buscarComidasAutorizadas,
  buscarPersonal,
  buscarSolicitudes,
  listarSectoresPendientes,
} from './servicio'

const MAX_PAGINAS = 8 // tope de páginas al listar un sector, para no pedir sin fin

/**
 * Pasa una persona del personal registrado al formato del kiosco, sin comidas autorizadas.
 *
 * @param {{id: number, dni: number, nombre: string, apellido: string, sector: {id: number}|null}} registro -
 *   la persona tal como la devuelve GET /personal.
 * @returns {object} la persona, con "comidas" vacío.
 */
function personaSinComidas(registro) {
  return {
    id: registro.id,
    dni: String(registro.dni),
    nombre: registro.nombre,
    apellido: registro.apellido,
    sector_id: registro.sector?.id ?? null,
    comidas: {},
  }
}

/**
 * Personal activo que coincide con los filtros. Si la consulta falla devuelve una lista
 * vacía: las comidas autorizadas ya se pidieron aparte y no hay que perderlas por esto.
 *
 * @param {{dni?: string, texto?: string}} filtros - qué buscar.
 * @returns {Promise<object[]>} las personas, sin comidas.
 */
async function personalRegistrado(filtros) {
  try {
    const registros = await buscarPersonal({ ...filtros, estado: 'activo' })
    return registros.map(personaSinComidas)
  } catch {
    return []
  }
}

/**
 * La persona con ese DNI y sus solicitudes de comida de hoy, en cualquier estado.
 *
 * Si no tiene ninguna solicitud pero está registrada, se devuelve igual, con las comidas
 * vacías: así se la puede ver y la pantalla explica que no pidió nada para hoy.
 *
 * @param {string} dni - DNI, solo con dígitos.
 * @returns {Promise<object|null>} la persona, o null si no figura en el personal.
 */
export async function personaPorDni(dni) {
  const dia = hoyLocal()
  const { comidas } = await buscarSolicitudes({ dni, fecha_desde: dia, fecha_hasta: dia })
  const conComidas = agruparPorPersona(comidas)[0]
  if (conComidas) return conComidas
  // la búsqueda por DNI del personal coincide por el principio: se queda con el DNI exacto
  const registradas = await personalRegistrado({ dni })
  return registradas.find((p) => p.dni === dni) ?? null
}

/**
 * Personas cuyo nombre o apellido contiene el texto, con sus solicitudes de comida de hoy.
 *
 * Incluye a las que están registradas pero no pidieron nada para hoy (con las comidas
 * vacías), para que quien atiende las pueda ver y saber por qué no se les entrega.
 *
 * @param {string} texto - parte del nombre o del apellido.
 * @returns {Promise<object[]>} las personas encontradas, ordenadas por apellido.
 */
export async function personasPorNombre(texto) {
  const dia = hoyLocal()
  const [respuesta, registradas] = await Promise.all([
    buscarSolicitudes({ nya: texto, fecha_desde: dia, fecha_hasta: dia }),
    personalRegistrado({ texto }),
  ])
  const personas = agruparPorPersona(respuesta.comidas)
  for (const registrada of registradas) {
    if (!personas.some((p) => p.id === registrada.id)) personas.push(registrada)
  }
  return personas.sort((a, b) => a.apellido.localeCompare(b.apellido, 'es'))
}

/**
 * Sectores con comidas pendientes de hoy para un tipo de comida.
 *
 * @param {number} idTipoComida - id del tipo de comida en la API.
 * @returns {Promise<Array<{id: number, nombre: string, pendientes: number}>>} de más a menos pendientes.
 */
export async function sectoresConPendientes(idTipoComida) {
  return listarSectoresPendientes({ tipo_comida: idTipoComida, fecha: hoyLocal() })
}

/**
 * Personas de un sector con la comida de hoy autorizada.
 *
 * Pide todas las páginas (hasta un tope) y devuelve las personas agrupadas.
 *
 * @param {number} idSector - id del sector.
 * @param {number} idTipoComida - id del tipo de comida en la API.
 * @returns {Promise<object[]>} las personas del sector, con sus comidas.
 */
export async function personasPorSector(idSector, idTipoComida) {
  const dia = hoyLocal()
  const filas = []
  let pagina = 1
  let totalPaginas
  do {
    const respuesta = await buscarComidasAutorizadas({
      sector: idSector,
      tipo_comida: idTipoComida,
      fecha_desde: dia,
      fecha_hasta: dia,
      pagina,
    })
    filas.push(...respuesta.comidas)
    totalPaginas = respuesta.total_paginas
    pagina += 1
  } while (pagina <= totalPaginas && pagina <= MAX_PAGINAS)
  return agruparPorPersona(filas)
}

/**
 * Agrupa las filas del listado de comidas autorizadas por persona.
 *
 * @param {Array<{tipo_comida: number, ya_entregada: boolean, estado: string, menu: {id: number, nombre: string},
 *   persona: {id: number, dni: string, nombre: string, apellido: string, sector_id: number}}>} filas -
 *   la propiedad "comidas" de la respuesta de la API.
 * @returns {Array<{id: number, dni: string, nombre: string, apellido: string, sector_id: number,
 *   comidas: Record<number, {entregada: boolean, entregadaEn: string|null, estado: string,
 *   menu: {id: number, nombre: string}}>}>}
 *   una entrada por persona; "comidas" tiene una clave por cada tipo de comida autorizada.
 */
export function agruparPorPersona(filas) {
  const porPersona = new Map()
  for (const fila of filas) {
    if (!porPersona.has(fila.persona.id)) {
      porPersona.set(fila.persona.id, { ...fila.persona, comidas: {} })
    }
    porPersona.get(fila.persona.id).comidas[fila.tipo_comida] = {
      entregada: fila.ya_entregada,
      entregadaEn: fila.entregada_en ?? null,
      estado: fila.estado,
      menu: fila.menu,
    }
  }
  return [...porPersona.values()]
}
