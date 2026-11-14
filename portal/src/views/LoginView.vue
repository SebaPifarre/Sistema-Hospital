<script setup>
/**
 * Pantalla de inicio de sesión con email y contraseña.
 *
 * Valida los campos antes de enviar, deshabilita el botón mientras espera la
 * respuesta y muestra el error de la API. Si el login sale bien vuelve a la ruta
 * que se quería abrir (query "volver", la pone el guard) o al inicio.
 */
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const email = ref('')
const password = ref('')
const errores = ref({})
const errorGeneral = ref('')
const enviando = ref(false)

const FORMATO_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

/**
 * Valida los campos del formulario y deja los mensajes en errores.
 *
 * @returns {boolean} true si se puede enviar.
 */
function validar() {
  const e = {}
  if (!email.value.trim()) e.email = 'Ingresá tu email'
  else if (!FORMATO_EMAIL.test(email.value.trim())) e.email = 'El email no tiene un formato válido'
  if (!password.value) e.password = 'Ingresá tu contraseña'
  errores.value = e
  return Object.keys(e).length === 0
}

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
  return typeof volver === 'string' && volver.startsWith('/') && !volver.startsWith('//') ? volver : '/'
}

/**
 * Envía las credenciales y, si son válidas, entra al portal.
 */
async function iniciarSesion() {
  errorGeneral.value = ''
  if (!validar()) return

  enviando.value = true
  try {
    await auth.login(email.value.trim(), password.value)
    router.replace(rutaDeVuelta())
  } catch (e) {
    errorGeneral.value = e.detalle
    password.value = ''
  } finally {
    enviando.value = false
  }
}
</script>

<template>
  <main class="login">
    <form class="tarjeta formulario" novalidate @submit.prevent="iniciarSesion">
      <h1>Portal de Viandas</h1>
      <p class="subtitulo">Iniciá sesión para continuar</p>

      <p v-if="errorGeneral" class="aviso aviso-error" role="alert">{{ errorGeneral }}</p>

      <div class="campo">
        <label for="email">Email</label>
        <div class="control" :class="{ invalido: errores.email }">
          <input
            id="email"
            v-model="email"
            type="email"
            autocomplete="username"
            :aria-invalid="!!errores.email"
            :disabled="enviando"
          />
        </div>
        <p v-if="errores.email" class="error-campo">{{ errores.email }}</p>
      </div>

      <div class="campo">
        <label for="password">Contraseña</label>
        <div class="control" :class="{ invalido: errores.password }">
          <input
            id="password"
            v-model="password"
            type="password"
            autocomplete="current-password"
            :aria-invalid="!!errores.password"
            :disabled="enviando"
          />
        </div>
        <p v-if="errores.password" class="error-campo">{{ errores.password }}</p>
      </div>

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
