<script setup>
/**
 * Pantalla de inicio de sesión: con email y contraseña, o con una cuenta de Google.
 *
 * Valida los campos antes de enviar, deshabilita el formulario mientras espera la
 * respuesta y muestra el error de la API. Si el login sale bien vuelve a la ruta
 * que se quería abrir (query "volver", la pone el guard) o al inicio.
 */
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useFormulario } from '@/composables/useFormulario'
import { useBotonGoogle } from '@/composables/useBotonGoogle'
import { requerido, email } from '@/utils/validaciones'
import CampoFormulario from '@/componentes/CampoFormulario.vue'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const contenedorGoogle = ref(null)
const ingresandoConGoogle = ref(false)
const { disponible: googleDisponible, error: errorGoogle } = useBotonGoogle(
  contenedorGoogle,
  iniciarSesionConGoogle,
)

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
  if (ingresandoConGoogle.value) return
  try {
    const ok = await enviar((datos) => auth.login(datos.email.trim(), datos.password))
    if (ok) router.replace(rutaDeVuelta())
  } catch (e) {
    cargar({ email: valores.email }) // borra la contraseña sin marcarla como faltante
    errores.value = { general: e.detalle }
  }
}

/**
 * Recibe el ID token de la cuenta elegida en la ventana de Google y entra al portal.
 *
 * La API decide si esa cuenta puede entrar (usuario registrado, activo y con un rol
 * del portal); si no, su mensaje se muestra arriba del formulario. Si la persona
 * cierra la ventana de Google, GIS no llama a esta función: no es un error.
 *
 * @param {string} idToken - el ID token que devolvió Google. No se guarda ni se muestra.
 */
async function iniciarSesionConGoogle(idToken) {
  if (ingresandoConGoogle.value || enviando.value) return
  ingresandoConGoogle.value = true
  errores.value = {}
  try {
    await auth.loginConGoogle(idToken)
    router.replace(rutaDeVuelta())
  } catch (e) {
    errores.value = { general: e.detalle }
  } finally {
    ingresandoConGoogle.value = false
  }
}

// el formulario queda deshabilitado mientras se espera cualquiera de los dos logins
const ocupado = computed(() => enviando.value || ingresandoConGoogle.value)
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
          :disabled="ocupado"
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
          :disabled="ocupado"
        />
      </CampoFormulario>

      <button type="submit" class="boton boton-primario" :disabled="ocupado">
        {{ enviando ? 'Ingresando…' : 'Ingresar' }}
      </button>

      <template v-if="googleDisponible">
        <p class="separador" aria-hidden="true"><span>o</span></p>
        <!-- GIS dibuja el botón acá; mientras se espera a la API queda tapado para no elegir otra cuenta -->
        <div class="google" :class="{ ocupado: ingresandoConGoogle }" :aria-busy="ingresandoConGoogle">
          <div ref="contenedorGoogle" class="google-boton"></div>
        </div>
        <p v-if="ingresandoConGoogle" class="estado-google" role="status">Ingresando con Google…</p>
        <p v-if="errorGoogle" class="aviso aviso-error" role="alert">{{ errorGoogle }}</p>
      </template>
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

/* línea con una "o" en el medio, entre el botón Ingresar y el de Google */
.separador {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 2px 0;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

.separador::before,
.separador::after {
  content: '';
  flex: 1;
  border-top: 1px solid var(--borde);
}

.google {
  display: flex;
  justify-content: center;
  min-height: 44px; /* lo que ocupa el botón de GIS en tamaño "large": que no salte al aparecer */
}

.google-boton {
  width: 100%;
}

/* el botón de GIS es un iframe con un documento claro: si el iframe hereda color-scheme dark
   (tema oscuro), el navegador le pinta un fondo blanco opaco alrededor del botón */
.google-boton :deep(iframe) {
  color-scheme: light;
}

.google.ocupado {
  opacity: 0.5;
  pointer-events: none;
}

.estado-google {
  margin: -6px 0 0;
  text-align: center;
  color: var(--texto-suave);
  font-size: 0.9rem;
}
</style>
