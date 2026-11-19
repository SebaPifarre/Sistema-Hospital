/**
 * Rutas del portal.
 *
 * Las pantallas con sesión van como hijas de LayoutPrincipal (barra superior). Cada
 * módulo agrega las suyas importando su rutas.js y sumándolo a "children", con
 * meta.roles indicando qué roles pueden entrar (usar las constantes de utils/roles).
 * El login es la única ruta pública.
 */
import { createRouter, createWebHistory } from 'vue-router'
import { protegerRutas } from './guards'
import LayoutPrincipal from '@/layouts/LayoutPrincipal.vue'
import HomeView from '@/views/HomeView.vue'
import rutasCupos from '@/modules/cupos/rutas'
import rutasReportes from '@/modules/reportes/rutas'
import rutasAutorizacion from '@/modules/autorizacion/rutas'
import rutasEntregas from '@/modules/entregas/rutas'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/LoginView.vue'),
      meta: { publica: true },
    },
    {
      path: '/mantenimiento',
      name: 'mantenimiento',
      component: () => import('@/views/Mantenimientoview.vue'),
      meta: { publica: true },
    },
    {
      path: '/',
      name: 'portal',
      component: LayoutPrincipal,
      children: [
        { path: '', name: 'inicio', component: HomeView },
        {
          // sin meta.roles: todos los usuarios con sesión ven su perfil
          path: 'perfil',
          name: 'perfil',
          component: () => import('@/views/PerfilView.vue'),
        },
        {
          path: 'acceso-denegado',
          name: 'acceso-denegado',
          component: () => import('@/views/AccesoDenegadoView.vue'),
        },
        ...rutasCupos,
        ...rutasReportes,
        ...rutasAutorizacion,
      ],
    },
    // el kiosco del Sector Comedor tiene su propio layout: va fuera de LayoutPrincipal
    ...rutasEntregas,
  ],
})

protegerRutas(router)

export default router
