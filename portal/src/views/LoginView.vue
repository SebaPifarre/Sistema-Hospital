<script setup>
/**
 * Pantalla de inicio de sesión con email y contraseña, o con una cuenta de Google
 * (maqueta v3, página 5).
 *
 * A la izquierda, la portada fija: el arco del día con la hora y la comida en curso
 * sobre el celeste del hospital y, abajo, la foto del frente teñida con el mismo
 * degradé. A la derecha, el formulario.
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
import IconoLinea from '@/componentes/IconoLinea.vue'
import ArcoDelDia from '@/componentes/ArcoDelDia.vue'
import logo from '@/recursos/imagenes/logo-hospital.png'
import foto from '@/recursos/imagenes/hospital-frente.jpg'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const verPassword = ref(false)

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
    <section class="portada" aria-label="Hospital de Niños Sor María Ludovica">
      <div class="marca">
        <img :src="logo" alt="" class="sello" />
        <span class="separador" aria-hidden="true"></span>
        <span class="sistema">
          <b>Alimentación</b>
          <span>Portal del personal</span>
        </span>
      </div>

      <ArcoDelDia class="arco-portada" />

      <img :src="foto" alt="" class="foto" />
      <div class="hospital">
        <p class="nombre">
          <span>Hospital de Niños</span>
          <span>Sor María Ludovica</span>
        </p>
        <p class="lugar">La Plata</p>
      </div>
    </section>

    <section class="acceso">
      <form class="tarjeta formulario" novalidate @submit.prevent="iniciarSesion">
        <h1>Ingresá al portal</h1>

        <p v-if="errores.general" class="aviso aviso-error" role="alert">{{ errores.general }}</p>

        <CampoFormulario id="email" etiqueta="Email" :error="errores.email" v-slot="{ aria }">
          <IconoLinea nombre="email" />
          <input
            id="email"
            v-model="valores.email"
            v-bind="aria"
            type="email"
            autocomplete="username"
            placeholder="nombre@ludovica.gba.gob.ar"
            :disabled="ocupado"
          />
        </CampoFormulario>

        <CampoFormulario
          id="password"
          etiqueta="Contraseña"
          :error="errores.password"
          v-slot="{ aria }"
        >
          <IconoLinea nombre="llave" />
          <input
            id="password"
            v-model="valores.password"
            v-bind="aria"
            :type="verPassword ? 'text' : 'password'"
            autocomplete="current-password"
            :disabled="ocupado"
          />
          <button
            type="button"
            class="mostrar"
            :aria-pressed="verPassword"
            @click="verPassword = !verPassword"
          >
            <IconoLinea :nombre="verPassword ? 'ojo-tachado' : 'ojo'" />
            {{ verPassword ? 'Ocultar' : 'Mostrar' }}
          </button>
        </CampoFormulario>

        <button type="submit" class="boton boton-primario ingresar" :disabled="ocupado">
          {{ enviando ? 'Ingresando…' : 'Ingresar' }}
        </button>

        <template v-if="googleDisponible">
          <p class="separador-o" aria-hidden="true"><span>o</span></p>
          <!-- GIS dibuja el botón acá; mientras se espera a la API queda tapado para no elegir otra cuenta -->
          <div class="google" :class="{ ocupado: ingresandoConGoogle }" :aria-busy="ingresandoConGoogle">
            <div ref="contenedorGoogle" class="google-boton"></div>
          </div>
          <p v-if="ingresandoConGoogle" class="estado-google" role="status">Ingresando con Google…</p>
          <p v-if="errorGoogle" class="aviso aviso-error" role="alert">{{ errorGoogle }}</p>
        </template>
      </form>
    </section>
  </main>
</template>

<style scoped>
.login {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
}

/* ---------- portada: fija, igual en los dos temas ---------- */

.portada {
  position: relative;
  isolation: isolate;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  padding: 36px 48px 44px;
  color: var(--tinta);
  /* el celeste de la barra arriba, que baja hasta el marino donde está la foto */
  background: linear-gradient(
    180deg,
    #94d1e0 0%,
    var(--barra) 36%,
    #3e8ba7 62%,
    var(--marino) 86%,
    var(--tinta) 100%
  );
}

.marca {
  display: flex;
  align-items: center;
  gap: 14px;
}

/* del logo queda solo el disco: el nombre del hospital va abajo, sobre la foto */
.sello {
  width: 40px;
  height: 46px;
  object-fit: cover;
  object-position: left center;
}

.separador {
  width: 1.5px;
  align-self: stretch;
  margin: 4px 0;
  border-radius: 2px;
  background: rgb(13 42 71 / 25%);
}

.sistema {
  display: flex;
  flex-direction: column;
  line-height: 1.15;
}

.sistema b {
  font-size: 16px;
  font-weight: 760;
  font-stretch: 118%;
}

.sistema span {
  font-size: 12.5px;
  opacity: 0.78;
}

.arco-portada {
  width: 100%;
  max-width: 620px;
  align-self: center;
  margin-top: clamp(32px, 7vh, 88px);
}

/* la foto toma el color del degradé de atrás (luminosity) y se funde hacia arriba */
.foto {
  position: absolute;
  inset: auto 0 0;
  z-index: -1;
  width: 100%;
  height: 54%;
  object-fit: cover;
  object-position: center 30%;
  mix-blend-mode: luminosity;
  opacity: 0.9;
  mask-image: linear-gradient(to bottom, transparent 0%, #000 60%);
}

/* oscurece el pie para que el nombre se lea en blanco */
.portada::after {
  content: '';
  position: absolute;
  inset: auto 0 0;
  z-index: -1;
  height: 40%;
  background: linear-gradient(to top, rgb(13 42 71 / 75%), transparent);
  pointer-events: none;
}

.hospital {
  margin-top: auto;
  color: #fff;
}

.nombre {
  margin: 0;
  font-size: clamp(26px, 2.8vw, 42px);
  font-weight: 760;
  font-stretch: 120%;
  line-height: 1.06;
  letter-spacing: -0.015em;
}

.nombre span {
  display: block;
}

.lugar {
  margin: 10px 0 0;
  font-size: 15px;
  font-weight: 600;
  opacity: 0.8;
}

/* ---------- formulario ---------- */

.acceso {
  display: grid;
  /* la columna no puede crecer más que la pantalla: sin esto, el ancho natural de los
     campos empuja la tarjeta afuera en los teléfonos chicos */
  grid-template-columns: minmax(0, 1fr);
  place-items: center;
  padding: 40px 24px;
  background:
    radial-gradient(
      circle at 85% 8%,
      color-mix(in srgb, var(--barra) 22%, transparent),
      transparent 45%
    ),
    var(--fondo);
}

.formulario {
  width: min(420px, 100%);
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 38px 34px 34px;
  border-radius: var(--radio-grande);
}

h1 {
  margin-bottom: 4px;
  font-size: 30px;
  line-height: 1.1;
  letter-spacing: -0.02em;
}

.mostrar {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-right: -4px;
  padding: 6px 4px;
  font: inherit;
  font-size: 14px;
  font-weight: 620;
  color: var(--texto-suave);
  background: none;
  border: 0;
  border-radius: 8px;
  cursor: pointer;
}

.mostrar:hover {
  color: var(--texto);
}

.mostrar:focus-visible {
  outline: 2px solid var(--datos);
  outline-offset: 2px;
}

.ingresar {
  min-height: 50px;
  margin-top: 6px;
  font-size: 16px;
}

/* línea con una "o" en el medio, entre el botón Ingresar y el de Google
   (no confundir con .separador, la rayita vertical de la portada) */
.separador-o {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
  color: var(--texto-suave);
  font-size: 14px;
}

.separador-o::before,
.separador-o::after {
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
  font-size: 14px;
}

/* ---------- tablet y celular: la portada arriba, el formulario abajo ---------- */

@media (max-width: 960px) {
  .login {
    grid-template-columns: minmax(0, 1fr);
  }

  .portada {
    padding: 20px 20px 22px;
  }

  .arco-portada {
    max-width: 480px;
    margin-top: 16px;
  }

  .hospital {
    padding-top: 64px;
  }

  .lugar {
    margin-top: 6px;
  }

  .acceso {
    padding: 28px 16px 48px;
  }

  .formulario {
    padding: 28px 22px 26px;
  }
}

/* teléfonos chicos (320–520 px): portada más baja para que el formulario aparezca antes */
@media (max-width: 520px) {
  .portada {
    padding: 16px 16px 18px;
  }

  .sello {
    width: 34px;
    height: 40px;
  }

  .arco-portada {
    margin-top: 6px;
  }

  .hospital {
    padding-top: 36px;
  }

  .nombre {
    font-size: 23px;
  }

  .lugar {
    margin-top: 4px;
    font-size: 13.5px;
  }

  .acceso {
    padding: 18px 12px 32px;
  }

  .formulario {
    gap: 14px;
    padding: 22px 18px;
    border-radius: var(--radio);
  }

  h1 {
    font-size: 25px;
  }
}

/* teléfono apaisado: no hay alto para apilar, así que vuelven las dos columnas, compactas */
@media (max-width: 960px) and (orientation: landscape) and (max-height: 520px) {
  .login {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }

  .portada {
    padding: 14px 20px 16px;
  }

  .arco-portada {
    max-width: 340px;
    margin-top: 4px;
  }

  .hospital {
    padding-top: 20px;
  }

  .nombre {
    font-size: 20px;
  }

  .lugar {
    font-size: 13px;
  }

  .acceso {
    padding: 16px;
  }

  .formulario {
    gap: 12px;
    padding: 18px;
    border-radius: var(--radio);
  }

  h1 {
    font-size: 22px;
  }

  .ingresar {
    min-height: 44px;
    margin-top: 2px;
  }
}
</style>
