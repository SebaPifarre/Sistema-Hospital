<script setup>
/**
 * Pantalla de inicio de sesión con email y contraseña.
 *
 * Valida los campos antes de enviar, deshabilita el botón mientras espera la
 * respuesta y muestra el error de la API. Si el login sale bien vuelve a la ruta
 * que se quería abrir (query "volver", la pone el guard) o al inicio.
 */
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useFormulario } from '@/composables/useFormulario'
import { requerido, email } from '@/utils/validaciones'
import CampoFormulario from '@/componentes/CampoFormulario.vue'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const { valores, errores, enviando, enviar, cargar } = useFormulario(
  { email: '', password: '' },
  {
    email: [requerido('Ingresá tu email'), email()],
    password: [requerido('Ingresá tu contraseña')],
  },
)

/**
 * Ruta a la que volver después del login.
 *
 * Solo acepta rutas internas ("/algo"), para que un link armado con
 * ?volver=https://otro-sitio no pueda mandar al usuario afuera del portal.
 *
 * @returns {string} la ruta guardada por el guard, o "/".
 */
function rutaDeVuelta() {
  const volver = route.query.volver
  return typeof volver === 'string' && volver.startsWith('/') && !volver.startsWith('//')
    ? volver
    : '/'
}

/**
 * Envía las credenciales y, si son válidas, entra al portal.
 *
 * Los errores del login (credenciales incorrectas, rol sin acceso) no son de un
 * campo: se muestran arriba del formulario y se borra la contraseña.
 */
async function iniciarSesion() {
  try {
    const ok = await enviar((datos) => auth.login(datos.email.trim(), datos.password))
    if (ok) router.replace(rutaDeVuelta())
  } catch (e) {
    cargar({ email: valores.email }) // borra la contraseña sin marcarla como faltante
    errores.value = { general: e.detalle }
  }
}
</script>

<template>
  <main class="login">
    <form class="tarjeta formulario" novalidate @submit.prevent="iniciarSesion">
      <h1>Portal de Viandas</h1>
      <p class="subtitulo">Iniciá sesión para continuar</p>

      <p v-if="errores.general" class="aviso aviso-error" role="alert">{{ errores.general }}</p>

      <CampoFormulario id="email" etiqueta="Email" :error="errores.email" v-slot="{ aria }">
        <input
          id="email"
          v-model="valores.email"
          v-bind="aria"
          type="email"
          autocomplete="username"
          :disabled="enviando"
        />
      </CampoFormulario>

      <CampoFormulario
        id="password"
        etiqueta="Contraseña"
        :error="errores.password"
        v-slot="{ aria }"
      >
        <input
          id="password"
          v-model="valores.password"
          v-bind="aria"
          type="password"
          autocomplete="current-password"
          :disabled="enviando"
        />
      </CampoFormulario>

      <button type="submit" class="boton boton-primario" :disabled="enviando">
        {{ enviando ? 'Ingresando…' : 'Ingresar' }}
      </button>
    </form>
  </main>
</template>

<style scoped>
.login {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 16px;
}

.formulario {
  width: 100%;
  max-width: 380px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 28px 24px;
}

h1 {
  font-size: 1.5rem;
}

.subtitulo {
  margin: -8px 0 4px;
  color: var(--texto-suave);
}
</style>
