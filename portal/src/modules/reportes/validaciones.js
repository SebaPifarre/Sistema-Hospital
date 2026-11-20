import { fecha, validarCampo } from '@/utils/validaciones'

/** Tipos de resumen que la vista permite exportar como CSV. */
const TIPOS_CSV = ['pedidos', 'autorizaciones', 'entregas']

/** Estados aceptados por el filtro de solicitudes de los reportes. */
const ESTADOS_SOLICITUD = ['confirmado', 'autorizado', 'rechazado']

/**
 * Valida los filtros de reportes y devuelve el primer mensaje de error.
 *
 * @param {object} estado Filtros que se van a aplicar.
 * @param {object} opcionesValidacion Datos auxiliares para validar catálogos y CSV.
 * @param {boolean} opcionesValidacion.csv Indica si se está validando una exportación.
 * @param {string} opcionesValidacion.tipoCsv Tipo de reporte seleccionado para exportar.
 * @param {object} opcionesValidacion.opciones Catálogos cargados para los filtros.
 * @param {Array} opcionesValidacion.agrupaciones Agrupaciones permitidas.
 * @param {Array} opcionesValidacion.condiciones Condiciones permitidas.
 * @returns {string} Mensaje del primer error, o cadena vacía si todo es válido.
 */
export function obtenerErrorFiltrosReporte(
  estado,
  { csv = false, tipoCsv, opciones, agrupaciones, condiciones },
) {
  if (csv && !TIPOS_CSV.includes(tipoCsv)) {
    return 'Elegí un tipo de reporte válido para exportar.'
  }

  if (estado.fecha_desde && validarCampo(estado.fecha_desde, [fecha()])) {
    return 'La fecha desde no es válida.'
  }
  if (estado.fecha_hasta && validarCampo(estado.fecha_hasta, [fecha()])) {
    return 'La fecha hasta no es válida.'
  }
  if (Boolean(estado.fecha_desde) !== Boolean(estado.fecha_hasta)) {
    return 'Completá las dos fechas para filtrar por período.'
  }
  if (csv && (!estado.fecha_desde || !estado.fecha_hasta)) {
    return 'Para descargar el CSV, indicá una fecha desde y una fecha hasta.'
  }
  if (estado.fecha_desde && estado.fecha_desde > estado.fecha_hasta) {
    return 'La fecha desde no puede ser posterior a la fecha hasta.'
  }

  const filtrosCatalogo = [
    ['sector', opciones.sectores, 'El sector seleccionado ya no está disponible.'],
    ['tipo_comida', opciones.comidas, 'El tipo de comida seleccionado ya no está disponible.'],
    ['tipo_menu', opciones.menus, 'El menú seleccionado ya no está disponible.'],
  ]
  for (const [campo, lista, mensaje] of filtrosCatalogo) {
    if (
      estado[campo] &&
      (!lista.length || !lista.some((opcion) => String(opcion.id) === String(estado[campo])))
    ) {
      return mensaje
    }
  }
  if (!agrupaciones.some((opcion) => opcion.id === estado.agrupar_por)) {
    return 'Elegí una agrupación válida.'
  }
  if (!condiciones.some((opcion) => opcion.id === estado.condicion)) {
    return 'Elegí una condición válida.'
  }
  if (estado.estado && !ESTADOS_SOLICITUD.includes(estado.estado)) {
    return 'Elegí un estado de solicitud válido.'
  }

  return ''
}
