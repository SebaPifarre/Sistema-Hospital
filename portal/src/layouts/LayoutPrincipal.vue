<script setup>
/**
 * Layout de las pantallas con sesión (maqueta v3, páginas 19, 27 y 29).
 *
 * Barra superior celeste con el logo del hospital, las secciones del rol como
 * pestañas, la fecha y hora, el botón de tema claro/oscuro y el usuario (nombre, rol
 * y, para el Jefe de Servicio, el sector), con un menú para cerrar sesión. En
 * pantallas chicas la barra queda con el logo, el tema y el usuario, y las secciones
 * bajan a una barra inferior.
 * Debajo va la pantalla de la ruta (RouterView).
 */
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useUsuario } from '@/stores/useUsuario'
import { ROLES } from '@/utils/roles'
import { seccionesDelRol } from './secciones'
import IconoLinea from '@/componentes/IconoLinea.vue'
import BotonTema from '@/componentes/BotonTema.vue'
import AvatarUsuario from '@/componentes/AvatarUsuario.vue'
import logo from '@/recursos/imagenes/logo-hospital.png'

const auth = useAuthStore()
const router = useRouter()
const { nombre, apellido, email, rol, sector, tieneRol } = useUsuario()

const secciones = computed(() => seccionesDelRol(rol.value, router))
const iniciales = computed(() => `${nombre.value?.[0] ?? ''}${apellido.value?.[0] ?? ''}`.toUpperCase())
const detalleRol = computed(() =>
  tieneRol(ROLES.JEFE_SERVICIO) && sector.value ? `${rol.value} · ${sector.value}` : rol.value,
)

// ---------- fecha y hora (se actualiza cada 30 segundos) ----------

const ahora = ref(new Date())
let reloj = null

const fecha = computed(() => {
  const dia = ahora.value.toLocaleDateString('es-AR', { weekday: 'long' })
  const numeros = ahora.value.toLocaleDateString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric' })
  const hora = ahora.value.toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
  return `${dia} ${numeros} · ${hora}`
})

// ---------- menú del usuario ----------

const menuAbierto = ref(false)
const menu = ref(null)
const cerrando = ref(false)

/**
 * Cierra el menú del usuario si el click fue afuera de él.
 *
 * @param {MouseEvent} evento - el click en la página.
 */
function clickAfuera(evento) {
  if (menu.value && !menu.value.contains(evento.target)) menuAbierto.value = false
}

/**
 * Cierra la sesión en el servidor y vuelve al login.
 */
async function cerrarSesion() {
  cerrando.value = true
  await auth.logout()
  cerrando.value = false
  menuAbierto.value = false
  router.replace({ name: 'login' })
}

onMounted(() => {
  reloj = setInterval(() => (ahora.value = new Date()), 30_000)
  document.addEventListener('click', clickAfuera)
})

onBeforeUnmount(() => {
  clearInterval(reloj)
  document.removeEventListener('click', clickAfuera)
})
</script>

<template>
  <div class="layout" :class="{ 'con-barra-inferior': secciones.length }">
    <header class="barra">
      <RouterLink :to="{ name: 'inicio' }" class="marca" aria-label="Ir al inicio">
        <img :src="logo" alt="HIAEP Sor María Ludovica" class="logo" />
        <span class="separador"></span>
        <span class="sistema">
          <strong>Alimentación</strong>
          <small>Portal del personal</small>
        </span>
      </RouterLink>

      <nav v-if="secciones.length" class="pestanas" aria-label="Secciones">
        <RouterLink v-for="s in secciones" :key="s.ruta" :to="{ name: s.ruta }" class="pestana">
          <IconoLinea :nombre="s.icono" />
          {{ s.titulo }}
        </RouterLink>
      </nav>

      <div class="derecha">
        <span class="fecha numeros">
          <IconoLinea nombre="calendario" :tamano="16" />
          {{ fecha }}
        </span>

        <BotonTema />

        <div ref="menu" class="usuario">
          <button
            type="button"
            class="chip-usuario"
            :aria-expanded="menuAbierto"
            aria-haspopup="menu"
            @click="menuAbierto = !menuAbierto"
          >
            <AvatarUsuario v-if="email" :semilla="email" :tamano="32" animar="hover" />
            <span v-else class="avatar">{{ iniciales }}</span>
            <span class="datos">
              <span class="nombre">{{ nombre }} {{ apellido }}</span>
              <span class="rol">{{ detalleRol }}</span>
            </span>
            <IconoLinea nombre="flecha" :tamano="16" class="flecha" />
          </button>

          <div v-if="menuAbierto" class="menu tarjeta" role="menu">
            <div class="menu-encabezado">
              <strong>{{ nombre }} {{ apellido }}</strong>
              <span class="menu-email">{{ email }}</span>
              <span>{{ detalleRol }}</span>
            </div>
            <RouterLink
              :to="{ name: 'perfil' }"
              class="menu-opcion menu-opcion-neutra"
              role="menuitem"
              @click="menuAbierto = false"
            >
              <IconoLinea nombre="perfil" />
              Ver perfil
            </RouterLink>
            <button type="button" class="menu-opcion" role="menuitem" :disabled="cerrando" @click="cerrarSesion">
              <IconoLinea nombre="salir" />
              {{ cerrando ? 'Cerrando…' : 'Cerrar sesión' }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <main class="contenido">
      <RouterView />
    </main>

    <!-- en el celular las secciones bajan a una barra inferior -->
    <nav v-if="secciones.length" class="barra-inferior" aria-label="Secciones">
      <RouterLink v-for="s in secciones" :key="s.ruta" :to="{ name: s.ruta }" class="item-inferior">
        <IconoLinea :nombre="s.icono" :tamano="22" />
        <span>{{ s.titulo }}</span>
      </RouterLink>
    </nav>
  </div>
</template>

<style scoped>
.layout {
  position: relative;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  overflow-x: clip;
}

/* anillos decorativos arriba a la derecha, como en la maqueta */
.layout::before {
  content: '';
  position: absolute;
  top: -160px;
  right: -160px;
  width: 460px;
  height: 460px;
  border-radius: 50%;
  border: 48px solid color-mix(in srgb, var(--barra) 12%, transparent);
  pointer-events: none;
}

/* ---------- barra superior ---------- */

.barra {
  position: sticky;
  top: 0;
  z-index: 20;
  display: flex;
  align-items: center;
  gap: 16px;
  min-height: 60px;
  padding: 8px 16px;
  background: linear-gradient(180deg, #6db6c9, var(--barra));
  box-shadow: 0 1px 0 rgb(13 42 71 / 10%);
}

.marca {
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--tinta);
  text-decoration: none;
}

.logo {
  height: 34px;
}

.separador,
.sistema {
  display: none;
}

.separador {
  width: 1px;
  height: 30px;
  background: rgb(13 42 71 / 30%);
}

.sistema {
  flex-direction: column;
  line-height: 1.15;
}

.sistema strong {
  font-stretch: 115%;
}

.sistema small {
  font-size: 0.72rem;
  opacity: 0.8;
}

.pestanas {
  display: none;
  gap: 4px;
  padding: 4px;
  background: rgb(13 42 71 / 10%);
  border-radius: var(--radio-chico);
}

.pestana {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 7px 14px;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--tinta);
  text-decoration: none;
  border-radius: 9px;
  transition: background 0.15s;
}

.pestana:hover {
  background: rgb(255 255 255 / 30%);
}

.pestana.router-link-active {
  background: #fff;
  box-shadow: 0 1px 3px rgb(13 42 71 / 15%);
}

.derecha {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-left: auto;
}

.fecha {
  display: none;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--tinta);
  background: rgb(255 255 255 / 35%);
  border-radius: 10px;
}

.usuario {
  position: relative;
}

.chip-usuario {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 4px;
  font: inherit;
  color: var(--tinta);
  text-align: left;
  background: #fff;
  border: 0;
  border-radius: 999px;
  box-shadow: 0 1px 3px rgb(13 42 71 / 15%);
  cursor: pointer;
}

.chip-usuario:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.avatar {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  font-size: 0.78rem;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(160deg, var(--barra), var(--datos));
  border-radius: 50%;
}

.datos,
.flecha {
  display: none;
}

.datos {
  flex-direction: column;
  line-height: 1.2;
}

.nombre {
  font-size: 0.86rem;
  font-weight: 700;
}

.rol {
  font-size: 0.74rem;
  color: #4f6578;
}

.flecha {
  margin-right: 6px;
  color: #4f6578;
}

.menu {
  position: absolute;
  right: 0;
  top: calc(100% + 8px);
  min-width: 240px;
  padding: 8px;
  border: 1px solid var(--borde);
}

.menu-encabezado {
  display: flex;
  flex-direction: column;
  padding: 8px 10px 10px;
  margin-bottom: 6px;
  font-size: 0.9rem;
  border-bottom: 1px solid var(--borde);
}

.menu-encabezado span {
  font-size: 0.8rem;
  color: var(--texto-suave);
}

.menu-opcion {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 10px;
  font: inherit;
  font-weight: 600;
  color: var(--rechazado);
  background: none;
  border: 0;
  border-radius: 10px;
  cursor: pointer;
}

.menu-opcion:hover:not(:disabled) {
  background: var(--rechazado-fondo);
}

.menu-email {
  overflow-wrap: anywhere;
}

/* "Ver perfil": mismo formato que "Cerrar sesión", sin el rojo */
.menu-opcion-neutra {
  color: var(--texto);
  text-decoration: none;
}

.menu-opcion-neutra:hover:not(:disabled) {
  background: var(--superficie-suave);
}

.menu-opcion:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

/* ---------- contenido ---------- */

.contenido {
  position: relative;
  flex: 1;
  width: 100%;
  max-width: 1240px;
  margin: 0 auto;
  padding: 20px 16px 32px;
}

.con-barra-inferior .contenido {
  padding-bottom: 96px;
}

/* ---------- barra inferior (celular) ---------- */

.barra-inferior {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 20;
  display: flex;
  justify-content: space-around;
  padding: 6px 8px calc(6px + env(safe-area-inset-bottom));
  background: var(--superficie);
  border-top: 1px solid var(--borde);
  box-shadow: 0 -4px 16px rgb(13 42 71 / 8%);
}

.item-inferior {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  padding: 6px 4px;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--texto-tenue);
  text-decoration: none;
  border-radius: 10px;
}

.item-inferior.router-link-active {
  color: var(--datos);
  background: color-mix(in srgb, var(--datos) 10%, transparent);
}

/* ---------- tablet ---------- */

@media (min-width: 640px) {
  .separador,
  .sistema {
    display: flex;
  }

  .datos {
    display: flex;
  }

  .flecha {
    display: block;
  }
}

/* ---------- escritorio: las secciones suben a la barra ---------- */

@media (min-width: 1024px) {
  .barra {
    padding: 10px 24px;
  }

  .pestanas {
    display: flex;
  }

  .barra-inferior {
    display: none;
  }

  .con-barra-inferior .contenido {
    padding-bottom: 32px;
  }

  .contenido {
    padding: 28px 24px 40px;
  }
}

@media (min-width: 1200px) {
  .fecha {
    display: inline-flex;
  }
}
</style>
