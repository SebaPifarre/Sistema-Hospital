<script setup>
/**
 * Perfil del usuario logueado: los datos que devuelve GET /api/auth/me.
 *
 * Se entra desde el menú del usuario de la barra superior ("Ver perfil"). Es de
 * solo lectura: los datos los administra el Administrador desde la app de
 * administración. Al abrirla vuelve a pedir /auth/me, así muestra los datos
 * actuales aunque los hayan cambiado después de iniciar sesión.
 */
import { computed, onMounted, ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useUsuario } from '@/stores/useUsuario'
import AvatarUsuario from '@/componentes/AvatarUsuario.vue'
import IconoLinea from '@/componentes/IconoLinea.vue'

const auth = useAuthStore()
const { nombre, apellido, email, rol, sector } = useUsuario()

const nombreCompleto = computed(() => `${nombre.value ?? ''} ${apellido.value ?? ''}`.trim())
const actualizando = ref(false)
const errorAlActualizar = ref(false)

const datos = computed(() => [
  { icono: 'perfil', etiqueta: 'Nombre', valor: nombre.value },
  { icono: 'perfil', etiqueta: 'Apellido', valor: apellido.value },
  { icono: 'email', etiqueta: 'Email', valor: email.value },
  { icono: 'personal', etiqueta: 'Rol', valor: rol.value },
  // solo los Jefes de Servicio tienen sector
  ...(sector.value ? [{ icono: 'inicio', etiqueta: 'Sector', valor: sector.value }] : []),
])

onMounted(async () => {
  actualizando.value = true
  try {
    await auth.cargarUsuario()
  } catch {
    // sin sesión el cliente HTTP ya lleva al login; si es otro error quedan los datos que había
    errorAlActualizar.value = true
  } finally {
    actualizando.value = false
  }
})
</script>

<template>
  <section class="perfil">
    <header class="tarjeta encabezado">
      <AvatarUsuario v-if="email" :semilla="email" :tamano="96" animar="always" />
      <div class="titulo">
        <h1>{{ nombreCompleto }}</h1>
        <p>{{ rol }}<template v-if="sector"> · {{ sector }}</template></p>
      </div>
    </header>

    <div class="tarjeta" :aria-busy="actualizando">
      <h2>Tus datos</h2>
      <dl class="datos">
        <div v-for="d in datos" :key="d.etiqueta" class="dato">
          <dt>
            <IconoLinea :nombre="d.icono" :tamano="16" />
            {{ d.etiqueta }}
          </dt>
          <dd>{{ d.valor }}</dd>
        </div>
      </dl>

      <p v-if="errorAlActualizar" class="aviso aviso-error" role="alert">
        No se pudieron actualizar los datos. Se muestran los del inicio de sesión.
      </p>
      <p class="nota">
        <IconoLinea nombre="candado" :tamano="16" />
        Tus datos los modifica el Administrador desde la app de administración.
      </p>
    </div>
  </section>
</template>

<style scoped>
.perfil {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-width: 720px;
  margin: 8px auto 0;
}

.tarjeta {
  padding: 24px;
}

.encabezado {
  display: flex;
  align-items: center;
  gap: 20px;
}

.titulo {
  min-width: 0;
}

h1 {
  margin: 0;
  font-size: clamp(1.4rem, 3vw, 1.8rem);
  line-height: 1.15;
  overflow-wrap: anywhere;
}

.titulo p {
  margin: 4px 0 0;
  color: var(--texto-suave);
}

h2 {
  margin: 0 0 12px;
  font-size: 1.05rem;
}

.datos {
  display: grid;
  gap: 0;
  margin: 0;
}

.dato {
  display: grid;
  grid-template-columns: 140px minmax(0, 1fr);
  gap: 12px;
  padding: 12px 0;
  border-bottom: 1px solid var(--borde);
}

.dato:last-child {
  border-bottom: 0;
}

dt {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

dd {
  margin: 0;
  font-weight: 600;
  overflow-wrap: anywhere;
}

.nota {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 16px 0 0;
  color: var(--texto-suave);
  font-size: 0.88rem;
}

@media (max-width: 520px) {
  .encabezado {
    flex-direction: column;
    text-align: center;
  }

  .dato {
    grid-template-columns: minmax(0, 1fr);
    gap: 4px;
  }
}
</style>
