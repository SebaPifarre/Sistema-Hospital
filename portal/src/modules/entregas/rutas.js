import { ROLES } from '@/utils/roles'
import LayoutKiosko from '@/layouts/LayoutKiosko.vue'

/**
 * Ruta del kiosco de entregas (Sector Comedor).
 *
 * Va en el primer nivel del router. "kiosco" es el nombre que usa secciones.js
 * para llevar al Sector Comedor a esta pantalla al iniciar sesión.
 */
export default [
  {
    path: '/kiosco',
    component: LayoutKiosko,
    meta: { roles: [ROLES.SECTOR_COMEDOR] },
    children: [
      {
        path: '',
        name: 'kiosco',
        component: () => import('./vistas/EntregasView.vue'),
      },
    ],
  },
]
