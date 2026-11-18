<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

// Comunicación con PedidosView.vue
const emit = defineEmits(['cerrar'])

// Datos del formulario.
const periodicidad = ref('diaria')
const fechaInicio = ref('')
const fechaFin = ref('')

// Sección que se está mostrando.
const seccionActiva = ref(null)

const personasSeleccionadas = ref([])

/**
 * Fecha actual en formato YYYY-MM-DD.
 *
 * Utilizamos la fecha local del navegador solamente
 * para facilitar la selección de fechas.
 * El backend realizará las validaciones definitivas.
 */
const fechaMinima = computed(() => {
  const ahora = new Date()

  const anio = ahora.getFullYear()
  const mes = String(ahora.getMonth() + 1).padStart(2, '0')
  const dia = String(ahora.getDate()).padStart(2, '0')

  return `${anio}-${mes}-${dia}`
})


/**
 * Verifica que los datos generales del formulario
 * estén completos y sean coherentes.
 */
const formularioValido = computed(() => {
  if (!periodicidad.value) return false

  if (!fechaInicio.value || !fechaFin.value) return false

  if (fechaFin.value < fechaInicio.value) return false

  return true
})


/**
 * Muestra u oculta una sección del formulario.
 */
function alternarSeccion(seccion) {
  if (seccionActiva.value === seccion) {
    seccionActiva.value = null
  } else {
    seccionActiva.value = seccion
  }
}



/**
 * Cierra el modal.
 */
function cerrar() {
  emit('cerrar')
}



/**
 * Permite cerrar el modal utilizando Escape.
 */
function manejarTecla(evento) {
  if (evento.key === 'Escape') {
    cerrar()
  }
}

onMounted(() => {
 // Lo q pasa acá es que addEventListener registra una función que se va a ejecutar cdo ocurra un evento.
 // Ese evento es 'keydown' -> el user presiona una tecla.
 // Y esa función es manejarTecla
  window.addEventListener('keydown', manejarTecla) 
})

onUnmounted(() => {
  window.removeEventListener('keydown', manejarTecla)
})

</script>