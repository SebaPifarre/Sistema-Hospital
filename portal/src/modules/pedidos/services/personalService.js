import cliente from '@/api/cliente'

import {
  obtenerTiposDePersonal,
  obtenerTiposDeMenu,
} from '@/modules/personal/services/personalService'

// Reutilizamos los servicios existentes.
export { obtenerTiposDeMenu }

/**
 * Obtiene el ID correspondiente al tipo Residente.
 */
export async function obtenerTipoResidenteId() {
  const tipos = await obtenerTiposDePersonal()

  const residente = tipos.find(
    (tipo) => tipo.nombre?.trim().toLowerCase() === 'residente'
  )

  if (!residente) {
    throw new Error('No se encontró el tipo de personal Residente.')
  }

  return residente.id
}

/**
 * Busca residentes activos por nombre, apellido o DNI.
 *
 * No restringe por sector: el backend aplica
 * los permisos correspondientes al usuario autenticado.
 *
 * Recupera todas las páginas de resultados.
 */
export async function buscarResidentes(tipoResidenteId, busqueda = '') {
  const termino = busqueda.trim()

  const filtros = {
    tipo: tipoResidenteId,
    estado: 'activo',
  }

  // Si el término contiene solamente números, buscamos por DNI.
  // En otro caso, buscamos por nombre o apellido.
  if (termino) {
    if (/^\d+$/.test(termino)) {
      filtros.dni = termino
    } else {
      filtros.texto = termino
    }
  }

  // Primera página.
  const primeraRespuesta = await cliente.get('/personal', {
    params: {
      ...filtros,
      pagina: 1,
    },
  })

  const primeraPagina = primeraRespuesta.data

  const residentes = [...(primeraPagina.data ?? [])]

  const totalPaginas = Number(primeraPagina.paginas ?? 1)

  if (totalPaginas <= 1) {
    return residentes
  }

  // Solicitamos las páginas restantes.
  const respuestasRestantes = await Promise.all(
    Array.from(
      { length: totalPaginas - 1 },
      (_, indice) =>
        cliente.get('/personal', {
          params: {
            ...filtros,
            pagina: indice + 2,
          },
        })
    )
  )

  for (const respuesta of respuestasRestantes) {
    residentes.push(...(respuesta.data.data ?? []))
  }

  return residentes
}