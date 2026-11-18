import process from 'node:process'
import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig(({ command }) => {
  // en desarrollo fuera de Docker no está definida (en Docker la pone compose.yaml);
  // el build de producción la toma de .env.production
  if (command === 'serve') process.env.VITE_API_URL ??= '/api'

  return {
    plugins: [vue(), vueDevTools()],
    resolve: {
      alias: {
        '@': fileURLToPath(new URL('./src', import.meta.url)),
      },
    },
    server: {
      host: true,
      port: 5173,
      strictPort: true,
      // en Docker sobre Windows los cambios del volumen montado no le llegan al contenedor:
      // sin polling, Vite no se entera y sigue sirviendo el código viejo (WATCH_POLLING la pone compose.yaml)
      watch: process.env.WATCH_POLLING === 'true' ? { usePolling: true, interval: 300 } : undefined,
      proxy: {
        '/api': {
          target: process.env.API_PROXY_TARGET ?? 'http://localhost:5000', // fuera de Docker no está definida
          changeOrigin: true,
        },
      },
    },
  }
})
