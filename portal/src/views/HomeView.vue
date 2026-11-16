<script setup>
/**
 * Pantalla de inicio del portal, después del login.
 *
 * Cada rol entra directo a su tarea (maqueta v3, página 4): si la primera sección
 * del rol ya tiene su ruta, redirige ahí. Si todavía no hay ninguna (los módulos
 * no están cargados), muestra una bienvenida.
 */
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUsuario } from '@/stores/useUsuario'
import { seccionesDelRol } from '@/layouts/secciones'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'

const router = useRouter()
const { nombre, rol } = useUsuario()

const primeraSeccion = computed(() => seccionesDelRol(rol.value, router)[0])

onMounted(() => {
  if (primeraSeccion.value) router.replace({ name: primeraSeccion.value.ruta })
})
</script>

<template>
  <section>
    <EncabezadoPagina icono="inicio" :titulo="`Hola, ${nombre ?? ''}`" bajada="Bienvenido al portal de viandas." />

    <div class="tarjeta aviso-vacio">
      <p>Todavía no hay secciones disponibles para tu rol.</p>
    </div>
  </section>
</template>

<style scoped>
.aviso-vacio {
  padding: 24px;
  color: var(--texto-suave);
}

.aviso-vacio p {
  margin: 0;
}
</style>
