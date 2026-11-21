
<script setup>
/**
 * Pantalla que se muestra cuando el portal está en mantenimiento.
 *
 * Presenta el mensaje enviado en `?mensaje=` o uno predeterminado, y comprueba
 * periódicamente si la API volvió a estar disponible. También permite iniciar
 * esa comprobación manualmente con el botón «Volver a intentar».
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useConfiguracionStore } from '@/stores/configuracion'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const configuracion = useConfiguracionStore()
/** Evita iniciar otra comprobación mientras una petición anterior sigue pendiente. */
const comprobando = ref(false)
/** Identificador del temporizador que repite la comprobación cada 15 segundos. */
let intervalo = null

/** Mensaje de mantenimiento de la URL o, si no hay uno válido, el texto predeterminado. */
const mensaje = computed(() =>
  typeof route.query.mensaje === 'string'
    ? route.query.mensaje
    : 'Estamos realizando tareas de mantenimiento. Volvé a intentarlo más tarde.',
)

/**
 * Comprueba si la sesión vuelve a ser válida y navega según la respuesta.
 *
 * Si la API responde correctamente, el usuario va al inicio. Si ya no hay una
 * sesión válida (401), va al login. Otros errores se dejan para la siguiente
 * comprobación automática o el próximo intento manual.
 *
 * Las llamadas simultáneas se ignoran mientras `comprobando` esté activo.
 *
 * @returns {Promise<void>}
 */
async function comprobarDisponibilidad() {
  if (comprobando.value) return

  comprobando.value = true
  try {
    await configuracion.cargar({ actualizar: true })
    if (configuracion.valores?.mantenimiento_activo) {
      if (configuracion.valores.mensaje_mantenimiento !== route.query.mensaje) {
        await router.replace({
          name: 'mantenimiento',
          query: { mensaje: configuracion.valores.mensaje_mantenimiento },
        })
      }
      return
    }

    try {
      await auth.cargarUsuario()
      await router.replace({ name: 'inicio' })
    } catch (error) {
      if (error?.status === 401) await router.replace({ name: 'login' })
    }
  } catch (error) {
    // Ante un fallo de red se conserva la pantalla y se reintenta luego.
  } finally {
    comprobando.value = false
  }
}

// Mantiene la pantalla al tanto de la recuperación del servicio sin intervención.
onMounted(() => {
  intervalo = window.setInterval(comprobarDisponibilidad, 15_000)
})

// Evita que el temporizador siga haciendo requests después de salir de la vista.
onBeforeUnmount(() => {
  window.clearInterval(intervalo)
})
</script>

<template>
  <main class="tarjeta mantenimiento" role="status">

    <div class="contenedor-tuerca" aria-hidden="true">
      <svg
        class="tuerca"
        viewBox="0 0 100 100"
        xmlns="http://www.w3.org/2000/svg"
      >
        <path
          d="M50 5 L76 20 L76 50 L50 65 L24 50 L24 20 Z"
          fill="none"
          stroke="currentColor"
          stroke-width="9"
          stroke-linejoin="round"
          transform="translate(0 15)"
        />
        <circle
          cx="50"
          cy="50"
          r="17"
          fill="none"
          stroke="currentColor"
          stroke-width="9"
        />
      </svg>
    </div>

    <h1>Sistema en mantenimiento</h1>
    <p>{{ mensaje }}</p>

    <button
      type="button"
      class="boton boton-primario"
      :disabled="comprobando"
      @click="comprobarDisponibilidad"
    >
      {{ comprobando ? 'Comprobando…' : 'Volver a intentar' }}
    </button>

  </main>
</template>

<style scoped>
.mantenimiento {
  max-width: 560px;
  margin: 64px auto;
  padding: 32px;
  text-align: center;
}

.contenedor-tuerca {
  display: flex;
  justify-content: center;
  margin-bottom: 24px;
  color: var(--datos);
}

.tuerca {
  width: 85px;
  height: 85px;
  animation: girar-tuerca 4s linear infinite;
}

@keyframes girar-tuerca {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

p {
  color: var(--texto-suave);
}

.boton {
  align-self: center;
  margin-top: 12px;
}

@media (prefers-reduced-motion: reduce) {
  .tuerca {
    animation: none;
  }
}
</style>
