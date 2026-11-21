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
  const { data } = await cliente.post('/requests', datos)
  return data
}


/**
 * Solicita al backend un permiso temporal para iniciar
 * una operación sobre pedidos.
 *
 * @param {string} operacion - "crear", "modificar" o "eliminar".
 * @param {number|null} pedidoId - ID del pedido para modificar o eliminar.
 * @returns {Promise<Object>} Permiso temporal y sus fechas de vigencia.
 */
export async function abrirPermisoPedido(operacion, pedidoId = null) {
  const { data } = await cliente.post(
    '/requests/operation-permits',
    {
      operacion,
      ...(pedidoId != null ? { pedido_id: pedidoId } : {}),
    },
    {
      errorCorteLocal: true,
    }
  )

  return data
}

/**
 * Cancela un permiso temporal cuando el usuario abandona el formulario.
 *
 * @param {string} token - Identificador del permiso.
 * @returns {Promise<void>}
 */
export async function cancelarPermisoPedido(token) {
  if (!token) return

  await cliente.delete(`/requests/operation-permits/${token}`, {
    sinAviso: true,
  })
}



/**
 * Envía un pedido nuevo junto con el permiso temporal
 * que acredita la apertura del formulario.
 *
 * @param {Object} datos - Datos del pedido.
 * @param {string} token - Permiso temporal.
 * @returns {Promise<Object>} Respuesta del backend.
 */
export async function crearPedidoConPermiso(datos, token) {
  const { data } = await cliente.post('/requests', datos, {
    headers: { 'X-Pedido-Permiso': token },
    conflictoPedidoLocal: true,
  })

  return data
}


/**
 * Modifica un pedido existente utilizando su permiso temporal.
 *
 * @param {number} id - ID del pedido.
 * @param {Object} datos - Nuevos datos del pedido.
 * @param {string} token - Permiso temporal.
 * @returns {Promise<Object>} Pedido actualizado.
 */
export async function modificarPedido(id, datos, token) {
  const { data } = await cliente.put(`/requests/${id}`, datos, {
    headers: { 'X-Pedido-Permiso': token },
  })

  return data
}



/**
 * Solicita la eliminación lógica de un pedido utilizando
 * un permiso temporal válido.
 *
 * @param {number} id - ID del pedido.
 * @param {string} token - Permiso temporal.
 * @returns {Promise<void>}
 */
export async function eliminarPedido(id, token) {
  await cliente.delete(`/requests/${id}`, {
    headers: { 'X-Pedido-Permiso': token },
  })
}


