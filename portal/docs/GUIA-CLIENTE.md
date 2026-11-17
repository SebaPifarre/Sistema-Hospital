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

# Formularios: validar antes de enviar

Todos los formularios usan tres piezas, igual que todas las llamadas usan `@/api/cliente`:

| Pieza | Qué resuelve |
|---|---|
| `@/utils/validaciones` | Las reglas (`requerido`, `email`, `dni`, `fecha`...) con sus mensajes |
| `@/composables/useFormulario` | Valores, errores por campo, botón deshabilitado mientras envía y los 400 de la API junto al campo |
| `@/componentes/CampoFormulario.vue` | Etiqueta, control, mensaje de error y atributos de accesibilidad |

**La vista no escribe regex, ni `if (!campo)`, ni un `enviando` propio.** Si falta una regla, se agrega en
`utils/validaciones.js`, así el DNI, el email y las fechas se validan igual en todo el portal.

## Ejemplo: `src/modules/personal/vistas/PersonaFormView.vue`

Alta y edición de personal fijo del Jefe de Servicio. El servicio sigue la misma forma que el de pedidos.
Si la API devuelve un dato con otra forma que la que espera al guardar, se adapta en el servicio, no en la
vista: acá `GET /personal/{id}` devuelve `tipo: { id, nombre }` y `PUT` espera `id_tipo_personal`.

```js
// src/modules/personal/servicio.js
import cliente from '@/api/cliente'

export async function obtenerPersona(id) {
  const { data } = await cliente.get(`/personal/${id}`)
  return { ...data.data, id_tipo_personal: data.data.tipo.id }
}

// el Jefe de Servicio solo carga personal fijo: es el tipo que no es Residente
export async function idPersonalFijo() {
  const { data } = await cliente.get('/personal/tipos')
  return data.data.find((t) => t.nombre.trim().toLowerCase() !== 'residente')?.id ?? ''
}

export async function listarMenus() {
  const { data } = await cliente.get('/personal/menus')
  return data.data
}

export async function crearPersona(persona) {
  const { data } = await cliente.post('/personal', persona)
  return data.data
}

export async function editarPersona(id, persona) {
  const { data } = await cliente.put(`/personal/${id}`, persona)
  return data.data
}
```

```vue
<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFormulario } from '@/composables/useFormulario'
import { requerido, nombre, longitud, dni } from '@/utils/validaciones'
import { useAvisosStore } from '@/stores/avisos'
import CampoFormulario from '@/componentes/CampoFormulario.vue'
import { obtenerPersona, idPersonalFijo, crearPersona, editarPersona, listarMenus } from '../servicio'

const route = useRoute()
const router = useRouter()
const id = route.params.id // undefined al crear
const menus = ref([])

// 1. valores iniciales (mismas claves que el JSON de la API) y reglas de cada campo.
//    id_tipo_personal no lo elige el usuario: se completa al montar y no lleva reglas
const { valores, errores, enviando, enviar, cargar } = useFormulario(
  { nombre: '', apellido: '', dni: '', menu_id: '', id_tipo_personal: '' },
  {
    nombre: [requerido('Ingresá el nombre'), nombre(), longitud(1, 100)],
    apellido: [requerido('Ingresá el apellido'), nombre(), longitud(1, 100)],
    dni: [requerido('Ingresá el DNI'), dni()],
    menu_id: [requerido('Elegí el tipo de menú')],
  },
)

// 2. al editar, cargar los datos actuales en el formulario
onMounted(async () => {
  menus.value = await listarMenus()
  if (id) cargar(await obtenerPersona(id))
  else valores.id_tipo_personal = await idPersonalFijo()
})

// 3. enviar: valida, deshabilita el botón, llama a la API y ubica los errores
async function guardar() {
  try {
    const ok = await enviar((datos) => (id ? editarPersona(id, datos) : crearPersona(datos)))
    if (!ok) return // había errores: ya se muestran junto a cada campo
    useAvisosStore().avisar(id ? 'Persona modificada' : 'Persona creada', 'exito')
    router.push({ name: 'personal' })
  } catch {
    // 409 (DNI repetido), 403...: ya lo mostró el cliente y el formulario conserva lo cargado
  }
}
</script>

<template>
  <form class="tarjeta" novalidate @submit.prevent="guardar">
    <h1>{{ id ? 'Editar persona' : 'Nueva persona' }}</h1>

    <p v-if="errores.general" class="aviso aviso-error" role="alert">{{ errores.general }}</p>

    <CampoFormulario id="nombre" etiqueta="Nombre" :error="errores.nombre" v-slot="{ aria }">
      <input id="nombre" v-model="valores.nombre" v-bind="aria" autocomplete="given-name" :disabled="enviando" />
    </CampoFormulario>

    <CampoFormulario id="apellido" etiqueta="Apellido" :error="errores.apellido" v-slot="{ aria }">
      <input id="apellido" v-model="valores.apellido" v-bind="aria" autocomplete="family-name" :disabled="enviando" />
    </CampoFormulario>

    <CampoFormulario id="dni" etiqueta="DNI" :error="errores.dni" v-slot="{ aria }">
      <input id="dni" v-model="valores.dni" v-bind="aria" inputmode="numeric" maxlength="8" :disabled="enviando" />
    </CampoFormulario>

    <CampoFormulario id="menu_id" etiqueta="Tipo de menú" :error="errores.menu_id" v-slot="{ aria }">
      <select id="menu_id" v-model="valores.menu_id" v-bind="aria" :disabled="enviando">
        <option value="" disabled>Elegí una opción</option>
        <option v-for="m in menus" :key="m.id" :value="m.id">{{ m.nombre }}</option>
      </select>
    </CampoFormulario>

    <button type="submit" class="boton boton-primario" :disabled="enviando">
      {{ enviando ? 'Guardando…' : 'Guardar' }}
    </button>
  </form>
</template>
```

No se manda `sector_id`: la API lo toma del Jefe de Servicio autenticado. Un formulario del Servicio de
Alimentación sí lo tendría, con `requeridoSi((v) => esFijo(v.id_tipo_personal), 'Elegí un sector')`.

## Qué pasa en cada caso

| Situación | Qué ve el usuario |
|---|---|
| Campo vacío o con formato inválido | El mensaje bajo el campo y el foco en el primero inválido. No sale ningún request |
| El usuario corrige el campo (después del primer intento) | El error se actualiza mientras escribe |
| Request en curso | Botón deshabilitado; otro `enviar` no hace nada |
| 400 de la API con `campo` | El mensaje bajo ese campo, sin aviso flotante (si el formulario no tiene ese campo, va en `errores.general`) |
| 409, 403, 404, 400 sin `campo` | Aviso flotante del cliente. `enviar` relanza el error: la vista lo atrapa y, si el 409 significa que los datos cambiaron (un pedido ya autorizado), los recarga |
| 401, 500, sin red | Igual que cualquier request: login, o aviso con "Reintentar" |

## Convenciones

- **Las claves de los valores son las del JSON de la API** (`menu_id`, no `menu`). Así un 400 con `campo`
  cae solo en su lugar.
- **El `id` del input es el nombre del campo** (`id="dni"` para `valores.dni`). Lo usan la etiqueta y el
  foco en el primer error.
- **`enviar` devuelve `true` o `false`**, no la respuesta. Si se necesita lo que devolvió la API, se guarda
  dentro de la acción: `enviar(async (d) => { creada = await crearPersona(d) })`.

## Otros casos

**Reglas sobre el formulario entero** (por ejemplo, "elegí al menos una comida"): van en `reglasGenerales`.
Se evalúan cuando todos los campos están bien y el error se muestra en `errores.general`.

```js
const { valores, errores, enviar } = useFormulario(
  { desde: '', hasta: '', desayuno: false, almuerzo: false },
  {
    desde: [requerido('Elegí la fecha inicial'), fecha(), noPasada()],
    hasta: [requerido('Elegí la fecha final'), fecha(), noAnteriorA('desde')],
  },
  { reglasGenerales: [(v) => (v.desayuno || v.almuerzo ? null : 'Elegí al menos una comida')] },
)
```

**Validar mientras se escribe** (el DNI del kiosco): `validar('dni')` valida un solo campo y actualiza su
error.

**Un error propio de la vista** que no sale de una regla: se asigna `errores.value = { general: 'mensaje' }`.
El login lo hace con el error de credenciales incorrectas.

**Reglas disponibles** (todas aceptan un mensaje propio como último parámetro): `requerido`,
`requeridoSi(condicion)`, `email`, `dni`, `nombre`, `longitud(min, max)`, `enteroEntre(min, max)`,
`mayorQueCero`, `fecha`, `noPasada`, `noAnteriorA(otroCampo)`, `coincideCon(otroCampo)`. Las de formato no
marcan un campo vacío: para que sea obligatorio se suma `requerido()`.
