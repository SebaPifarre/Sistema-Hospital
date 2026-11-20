import { ROLES } from '@/utils/roles'

/**
 * Ruta de la vista de reportes.
 *
 * Se monta como ruta hija del layout principal y solo está disponible para
 * usuarios con el rol de Servicio de Alimentación.
 *
 * @returns {Array<object>} Configuración de rutas del módulo.
 */
export default [
  {
    path: 'reportes',
    name: 'reportes',
    component: () => import('./vistas/ReportesView.vue'),
    meta: { roles: [ROLES.SERVICIO_ALIMENTACION] },
  },
]
