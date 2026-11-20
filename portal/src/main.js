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

useConfiguracionStore(pinia).cargar().catch(() => {
  // El cliente HTTP ya informa el error; la aplicación puede funcionar
  // y volver a intentar cargar la configuración desde una vista.
})
