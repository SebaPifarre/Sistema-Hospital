import { ROLES } from '@/utils/roles'

const soloAlimentacion = { roles: [ROLES.SERVICIO_ALIMENTACION] }

export default [
    {
        path: 'autorizaciones',
        name: 'autorizaciones',
        component: () => import('./vistas/PorRevisarView.vue'),
        meta: soloAlimentacion,
    },
    {
        path: 'autorizaciones/:id(\\d+)', // solo ids numéricos
        name: 'autorizacion-detalle',
        component: () => import('./vistas/RevisarPedidoView.vue'),
        props: (ruta) => ({ id: Number(ruta.params.id) }), // la vista recibe el id como prop numérica
        meta: soloAlimentacion,
    },
    {
        path: 'residentes',
        name: 'residentes',
        component: () => import('./vistas/ResidentesView.vue'),
        meta: soloAlimentacion,
    },
]