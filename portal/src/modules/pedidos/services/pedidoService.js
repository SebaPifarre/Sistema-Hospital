import cliente from '@/api/cliente'

/**
 * Obtiene los pedidos del sector del usuario autenticado.
 *
 * @param {number} pagina Número de página.
 * @returns {Promise<Object>} Pedidos y datos de paginación.
 */
export async function obtenerPedidos(pagina = 1) {
  const { data } = await cliente.get('/requests', {
    params: {
      page: pagina,
      sort_by: 'fecha_inicio',
      order: 'desc',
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
 * Crea uno o más pedidos a partir de los datos del formulario.
 *
 * @param {Object} datos Datos del pedido.
 * @returns {Promise<Object>} Resultado de la creación.
 */
export async function crearPedido(datos) {
  const { data } = await cliente.post('/requests', datos)

  return data
}