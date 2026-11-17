import { ROLES } from '@/utils/roles'

export default [
    {
        path: 'cupos-sectores',
        name: 'cupos-sectores',
        component: () => import('./vistas/CuposView.vue'),
        meta:  
        {
            roles: [ROLES.SERVICIO_ALIMENTACION] 
        },
    }
]