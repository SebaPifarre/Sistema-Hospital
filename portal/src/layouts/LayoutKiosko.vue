<script setup>
/**
 * Layout del kiosco del Sector Comedor (tablet, solo con el tacto).
 *
 * Pantalla completa, sin menú de navegación ni opciones ajenas a la entrega: solo el
 * nombre de la pantalla, la fecha y la hora, y un acceso discreto (☰) para cerrar
 * sesión. Debajo va la pantalla de la ruta (RouterView).
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import logo from '@/recursos/imagenes/logo-hospital.png'

const router = useRouter()
const auth = useAuthStore()
const menuAbierto = ref(false)
const cerrando = ref(false)

// fecha (dd/mm/aaaa) y hora, que se actualizan solas
const ahora = ref(new Date())
let reloj = null
onMounted(() => {
  reloj = setInterval(() => (ahora.value = new Date()), 30_000)
})
onBeforeUnmount(() => clearInterval(reloj))

const fecha = computed(() =>
  ahora.value.toLocaleDateString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric' }),
)
const hora = computed(() =>
  ahora.value.toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }),
)

/** Cierra la sesión (aunque el servidor falle, se cierra la local) y va al login. */
async function cerrarSesion() {
  if (cerrando.value) return
  cerrando.value = true
  await auth.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <div class="kiosco">
    <header class="barra">
      <div class="marca">
        <img :src="logo" alt="" class="logo" />
        <strong>Entrega de comidas</strong>
      </div>
      <span class="reloj">{{ fecha }} · {{ hora }}</span>
      <div class="acceso">
        <button
          type="button"
          class="boton-menu"
          :aria-expanded="menuAbierto"
          aria-controls="menu-kiosco"
          aria-label="Menú"
          @click="menuAbierto = !menuAbierto"
        >
          <span aria-hidden="true">☰</span>
        </button>
        <ul v-if="menuAbierto" id="menu-kiosco" class="menu">
          <li>
            <button type="button" :disabled="cerrando" @click="cerrarSesion">Cerrar sesión</button>
          </li>
        </ul>
      </div>
    </header>
    <main class="contenido">
      <router-view />
    </main>
  </div>
</template>

<style scoped>
.kiosco {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.barra {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 10px 20px;
  color: var(--barra-texto);
  background: linear-gradient(180deg, var(--barra), var(--barra-2));
}

.marca {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 1.2rem;
}

.logo {
  height: 40px;
}

.reloj {
  font-size: 1.15rem;
  font-weight: 650;
}

.acceso {
  position: relative;
}

.boton-menu {
  min-width: 48px;
  min-height: 48px;
  font-size: 1.5rem;
  color: inherit;
  background: transparent;
  border: 1.5px solid currentcolor;
  border-radius: var(--radio-chico);
  cursor: pointer;
}

.menu {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  z-index: 10;
  min-width: 220px;
  margin: 0;
  padding: 8px;
  list-style: none;
  background: var(--superficie);
  border: 1px solid var(--borde);
  border-radius: var(--radio-chico);
  box-shadow: var(--sombra);
}

.menu button {
  width: 100%;
  min-height: 52px;
  padding: 0 16px;
  font: inherit;
  font-size: 1.1rem;
  text-align: left;
  color: var(--texto);
  background: transparent;
  border: 0;
  border-radius: var(--radio-chico);
  cursor: pointer;
}

.menu button:hover:not(:disabled) {
  background: var(--hundido);
}

.contenido {
  flex: 1;
  padding: 20px 16px 32px;
}

@media (width <= 600px) {
  .reloj {
    display: none;
  }
}
</style>
