import './recursos/estilos/base.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { useConfiguracionStore } from './stores/configuracion'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)

app.mount('#app')

const configuracion = useConfiguracionStore(pinia)
let consultaEnCurso = false

async function consultarMantenimiento() {
  if (consultaEnCurso) return

  consultaEnCurso = true
  try {
    await configuracion.cargar({ actualizar: true })
    const estado = configuracion.valores
    const rutaActual = router.currentRoute.value

    if (estado?.mantenimiento_activo && rutaActual.name !== 'mantenimiento') {
      await router.replace({
        name: 'mantenimiento',
        query: { mensaje: estado.mensaje_mantenimiento },
      })
    }
  } catch {
    // Si la API no responde, se conserva la pantalla actual y se vuelve a intentar.
  } finally {
    consultaEnCurso = false
  }
}

// Consulta al iniciar y luego periódicamente, incluso si el usuario no navega.
consultarMantenimiento()
window.setInterval(consultarMantenimiento, 30_000)
