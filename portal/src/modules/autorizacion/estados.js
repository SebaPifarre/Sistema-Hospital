/**
 * Cómo se muestran los estados de un pedido y si una solicitud es excepción.
 * Lo usan la lista de pedidos y la pantalla de revisar.
 */

const ESTADOS = {
    confirmado: { texto: 'Por revisar', clase: 'pastilla-revisar' },
    autorizado: { texto: 'Autorizado', clase: 'pastilla-autorizado' },
    rechazado: { texto: 'Rechazado', clase: 'pastilla-rechazado' },
}

export function estadoDe(pedido) {
    return ESTADOS[pedido.estado.toLowerCase()] ?? { texto: pedido.estado, clase: '' }
}

export function esExcepcion(solicitud) {
    return solicitud.tipo_solicitud.toLowerCase().startsWith('excep')
}