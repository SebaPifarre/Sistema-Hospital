import cliente from '@/api/cliente'

/**
 * Obtiene los pedidos del sector del usuario autenticado.
 *
 * @param {number} pagina Número de página.
 * @returns {Promise<Object>} Pedidos y datos de paginación.
 */
export async function obtenerPedidos(pagina = 1, filtros = {}) {
  const { data } = await cliente.get('/requests', {
    params: {
      page: pagina,
      sort_by: 'fecha_inicio',
      order: 'desc',
      ...filtros /* Me deja incorporar las propr del objet filtros dentro de params.*/
    },
  })

  return data
}

/**
 * Obtiene el detalle de un pedido.
 *
 * @param {number} pedidoId ID del pedido.
 * @returns {Promise<Object>} Pedido con sus solicitudes.
 */
export async function obtenerPedidoPorId(pedidoId) {
  const { data } = await cliente.get(`/requests/${pedidoId}`)

  return data
}

/**
 * Envía un pedido al backend.
 *
 * Los errores se mostrarán dentro del modal, por eso
 * evitamos que el interceptor muestre un aviso duplicado.
 */
export async function crearPedido(datos) {
  const { data } = await cliente.post('/requests', datos, {
    sinAviso: true,
  })

  return data
}