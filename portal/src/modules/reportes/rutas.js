import { ROLES } from '@/utils/roles'

export default [
  {
    path: 'reportes',
    name: 'reportes',
    component: () => import('./vistas/ReportesView.vue'),
    meta: { roles: [ROLES.SERVICIO_ALIMENTACION] },
  },
]
