/**
 * Búsquedas del kiosco: personas con comidas autorizadas para hoy.
 *
 * Arman las consultas a GET /authorized-meals y agrupan las filas (una por comida
 * autorizada) en una persona con todas sus comidas. Los errores llegan con la forma
 * { status, detalle, campo, errores } de @/api/cliente.
 */
import { hoy } from '@/utils/fechas'
import { buscarComidasAutorizadas, listarSectoresPendientes } from './servicio'

const MAX_PAGINAS = 8 // tope de páginas al listar un sector, para no pedir sin fin

/**
 * Comidas autorizadas de hoy de la persona con ese DNI.
 *
 * @param {string} dni - DNI, solo con dígitos.
 * @returns {Promise<object|null>} la persona con sus comidas, o null si no tiene ninguna hoy.
 */
export async function personaPorDni(dni) {
  const dia = hoy()
  const { comidas } = await buscarComidasAutorizadas({
    dni,
    fecha_desde: dia,
    fecha_hasta: dia,
  })
  return agruparPorPersona(comidas)[0] ?? null
}

/**
 * Personas con comidas autorizadas hoy cuyo nombre o apellido contiene el texto.
 *
 * @param {string} texto - parte del nombre o del apellido.
 * @returns {Promise<object[]>} las personas encontradas, con sus comidas.
 */
export async function personasPorNombre(texto) {
  const dia = hoy()
  const { comidas } = await buscarComidasAutorizadas({
    nya: texto,
    fecha_desde: dia,
    fecha_hasta: dia,
  })
  return agruparPorPersona(comidas)
}

/**
 * Sectores con comidas pendientes de hoy para un tipo de comida.
 *
 * @param {number} idTipoComida - id del tipo de comida en la API.
 * @returns {Promise<Array<{id: number, nombre: string, pendientes: number}>>} de más a menos pendientes.
 */
export async function sectoresConPendientes(idTipoComida) {
  return listarSectoresPendientes({ tipo_comida: idTipoComida, fecha: hoy() })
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
  const dia = hoy()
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
 * @param {Array<{tipo_comida: number, ya_entregada: boolean, menu: {id: number, nombre: string},
 *   persona: {id: number, dni: string, nombre: string, apellido: string, sector_id: number}}>} filas -
 *   la propiedad "comidas" de la respuesta de la API.
 * @returns {Array<{id: number, dni: string, nombre: string, apellido: string, sector_id: number,
 *   comidas: Record<number, {entregada: boolean, menu: {id: number, nombre: string}}>}>}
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
      menu: fila.menu,
    }
  }
  return [...porPersona.values()]
}
