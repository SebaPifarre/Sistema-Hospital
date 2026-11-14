# Ejemplo: conectar un módulo con la API

Todas las llamadas a la API pasan por `@/api/cliente`. El cliente manda la sesión, pone la URL base,
muestra los errores y, si la sesión venció, lleva al login. Las rutas van sin `/api`.

## 1. `src/modules/pedidos/servicio.js`: una función por endpoint

```js
import cliente from '@/api/cliente'

export async function listarPedidos(filtros = {}) {
  const { data } = await cliente.get('/requests', { params: filtros })
  return data
}

export async function crearPedido(pedido) {
  const { data } = await cliente.post('/requests', pedido)
  return data
}

export async function eliminarPedido(id) {
  await cliente.delete(`/requests/${id}`)
}
```

## 2. `src/modules/pedidos/vistas/PedidosView.vue`: llamar al servicio

```vue
<script setup>
import { onMounted, ref } from 'vue'
import { listarPedidos, eliminarPedido } from '../servicio'

const pedidos = ref([])

async function cargar() {
  pedidos.value = (await listarPedidos({ page: 1 })).pedidos
}

async function eliminar(id) {
  try {
    await eliminarPedido(id)
    await cargar()
  } catch (e) {
    if (e.status === 409) await cargar() // conflicto: los datos cambiaron, se recargan
  }
}

onMounted(cargar)
</script>
```

**Los errores los muestra el cliente**, en un aviso flotante (con "Reintentar" si falla la conexión o el
servidor). La vista no muestra nada: solo recarga sus datos ante un **409**. Si llegan al `catch`, los
errores tienen la forma `{ status, detalle }`.

Para un aviso propio (por ejemplo, de éxito): `useAvisosStore().avisar('Pedido eliminado', 'exito')`,
importando `useAvisosStore` de `@/stores/avisos`.

## 3. `src/modules/pedidos/rutas.js`: la ruta con sus roles

```js
import { ROLES } from '@/utils/roles'

export default [
  {
    path: 'pedidos',
    name: 'pedidos', // con el nombre de layouts/secciones.js aparece la pestaña en la barra
    component: () => import('./vistas/PedidosView.vue'),
    meta: { roles: [ROLES.JEFE_SERVICIO] },
  },
]
```

## 4. `src/router/index.js`: registrar las rutas

Si no se importan acá, las rutas no existen. Dónde se suman depende de si la pantalla lleva la barra:

```js
import rutasPedidos from '@/modules/pedidos/rutas'
import rutasKiosco from '@/modules/entregas/rutas'

routes: [
  { path: '/login', ... },
  {
    path: '/',
    component: LayoutPrincipal,
    children: [
      // ...
      ...rutasPedidos,   // con la barra arriba: la mayoría de las pantallas
    ],
  },
  ...rutasKiosco,        // sin la barra, a pantalla completa (ej.: el kiosco del comedor)
],
```

Las rutas hijas del layout van sin `/` al principio (`'pedidos'`); las de afuera, con `/` (`'/kiosco'`).
Las dos necesitan `meta.roles`.
