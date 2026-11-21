<script setup>
/**
 * Botón para cambiar entre el tema claro y el oscuro.
 *
 * El tema es el atributo data-tema de <html>; lo pone por primera vez un script de
 * index.html. Al tocar el botón se cambia el atributo y se guarda la elección en
 * localStorage ("tema"), así se mantiene al recargar. Sin elección guardada, el
 * portal sigue el tema del dispositivo.
 */
import { onBeforeUnmount, onMounted, ref } from 'vue'
import IconoLinea from './IconoLinea.vue'

defineProps({
  /** versión de 52 px, para el kiosco (áreas táctiles grandes). */
  grande: { type: Boolean, default: false },
})

const raiz = document.documentElement
const tema = ref(raiz.dataset.tema)

// el script de index.html puede cambiar el tema solo (si cambia el del dispositivo): se observa el atributo
const observador = new MutationObserver(() => (tema.value = raiz.dataset.tema))

/**
 * Pasa al otro tema y guarda la elección.
 */
function cambiar() {
  const nuevo = tema.value === 'oscuro' ? 'claro' : 'oscuro'
  raiz.dataset.tema = nuevo
  try {
    localStorage.setItem('tema', nuevo)
  } catch {
    // sin almacenamiento (por ejemplo, navegación privada): el cambio vale hasta recargar
  }
}

onMounted(() => observador.observe(raiz, { attributes: true, attributeFilter: ['data-tema'] }))
onBeforeUnmount(() => observador.disconnect())
</script>

<template>
  <button
    type="button"
    class="boton-tema"
    :class="{ grande }"
    :aria-label="tema === 'oscuro' ? 'Cambiar al tema claro' : 'Cambiar al tema oscuro'"
    :title="tema === 'oscuro' ? 'Tema claro' : 'Tema oscuro'"
    @click="cambiar"
  >
    <IconoLinea :nombre="tema === 'oscuro' ? 'sol' : 'luna'" />
  </button>
</template>

<style scoped>
.boton-tema {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  padding: 0;
  color: var(--tinta);
  background: rgb(255 255 255 / 35%);
  border: 0;
  border-radius: 10px;
  cursor: pointer;
  transition: background 0.15s;
}

.boton-tema.grande {
  width: 52px;
  height: 52px;
  background: rgb(255 255 255 / 90%);
  border-radius: 14px;
}

.boton-tema:hover {
  background: rgb(255 255 255 / 55%);
}

.boton-tema:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}
</style>
