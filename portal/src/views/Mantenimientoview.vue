
<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const comprobando = ref(false)
let intervalo = null

const mensaje = computed(() =>
  typeof route.query.mensaje === 'string'
    ? route.query.mensaje
    : 'Estamos realizando tareas de mantenimiento. Volvé a intentarlo más tarde.',
)

async function comprobarDisponibilidad() {
  if (comprobando.value) return

  comprobando.value = true
  try {
    await auth.cargarUsuario()
    await router.replace({ name: 'inicio' })
  } catch (error) {
    if (error?.status === 401) {
      await router.replace({ name: 'login' })
    }
  } finally {
    comprobando.value = false
  }
}

onMounted(() => {
  intervalo = window.setInterval(comprobarDisponibilidad, 15_000)
})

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
