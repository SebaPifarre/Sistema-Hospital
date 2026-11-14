<script setup>
/**
 * Pantalla que muestra el guard cuando el rol del usuario no puede entrar a la ruta pedida.
 */
import IconoLinea from '@/componentes/IconoLinea.vue'
</script>

<template>
  <section class="tarjeta acceso-denegado">
    <span class="icono"><IconoLinea nombre="candado" :tamano="28" /></span>
    <h1>Acceso denegado</h1>
    <p>Tu usuario no tiene permisos para ver esta pantalla.</p>
    <RouterLink :to="{ name: 'inicio' }" class="boton boton-primario">Volver al inicio</RouterLink>
  </section>
</template>

<style scoped>
.acceso-denegado {
  max-width: 460px;
  margin: 40px auto;
  padding: 32px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  text-align: center;
}

.icono {
  display: grid;
  place-items: center;
  width: 56px;
  height: 56px;
  color: var(--rechazado);
  background: var(--rechazado-fondo);
  border-radius: 50%;
}

h1 {
  font-size: 1.5rem;
}

p {
  margin: 0 0 8px;
  color: var(--texto-suave);
}
</style>
