<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import { api } from '../api/client'

const router = useRouter()
const auth = useAuth()
const menuAbierto = ref(false)

// fecha (dd/mm/aaaa) y hora que se actualizan solas
const ahora = ref(new Date())
let reloj
onMounted(() => { reloj = setInterval(() => (ahora.value = new Date()), 30_000) })
onBeforeUnmount(() => clearInterval(reloj))
const fecha = computed(() => ahora.value.toLocaleDateString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric' }))
const hora = computed(() => ahora.value.toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' }))

async function cerrarSesion() {
  await api('/auth/logout', { method: 'POST' }).catch(() => {})    // aunque falle, se cierra la sesion local
  auth.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="kiosco">
    <header class="kiosco__barra">
      <strong>Entrega de comidas</strong>
      <span>{{ fecha }} · {{ hora }}</span>
      <!-- acceso discreto: entregas del turno, totales del dia y cierre de sesion -->
      <button type="button" class="kiosco__menu-btn" :aria-expanded="menuAbierto" aria-controls="menu-kiosco" @click="menuAbierto = !menuAbierto">
        <span aria-hidden="true">☰</span><span class="visually-hidden">Menú</span>
      </button>
      <ul v-if="menuAbierto" id="menu-kiosco" class="kiosco__menu">
        <li><button type="button" disabled>Entregas del turno (pendiente)</button></li>
        <li><button type="button" disabled>Resumen del día (pendiente)</button></li>
        <li><button type="button" @click="cerrarSesion">Cerrar sesión</button></li>
      </ul>
    </header>
    <main class="kiosco__contenido">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.kiosco { min-height: 100vh; display: flex; flex-direction: column; }
.kiosco__barra { position: relative; display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.75rem 1rem; background: #1f3a5f; color: #fff; }
.kiosco__contenido { flex: 1; padding: 1rem; }
.kiosco__menu-btn { min-width: 48px; min-height: 48px; font-size: 1.5rem; background: transparent; color: inherit; border: 1px solid currentColor; border-radius: 0.5rem; }
.kiosco__menu { position: absolute; top: 100%; right: 0; z-index: 10; margin: 0; padding: 0.5rem; list-style: none; background: #fff; color: #0f172a; border: 1px solid #cbd5e1; display: flex; flex-direction: column; gap: 0.5rem; }
.kiosco__menu button { min-height: 48px; width: 100%; text-align: left; padding: 0 1rem; }
.visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
</style>
