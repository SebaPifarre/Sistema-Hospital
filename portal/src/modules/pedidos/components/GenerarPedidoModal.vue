<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useUsuario } from '@/stores/useUsuario'
import SelectorPersonal from './SelectorPersonal.vue'
import SelectorResidentes from './SelectorResidentes.vue'
import { crearPedido } from '../services/pedidoService'

// Comunicación con PedidosView.vue
const emit = defineEmits(['cerrar', 'creado'])


const creandoPedido = ref(false)
const errorCreacion = ref('')

const { sectorId } = useUsuario()

// Datos del formulario.
const periodicidad = ref('diaria')
const fechaInicio = ref('')
const fechaFin = ref('')

// Sección que se está mostrando.
const seccionActiva = ref(null)

const personasSeleccionadas = ref({})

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
 * Convierte una fecha de YYYY-MM-DD a DD-MM-YYYY.
 */
function convertirFecha(fecha) {
  const [anio, mes, dia] = fecha.split('-')

  return `${dia}-${mes}-${anio}`
}



/**
 * Transforma las personas y sus comidas seleccionadas
 * al formato esperado por validar_datos_pedido().
 */
function construirPayload() {
  const payload = {
    periodicidad: periodicidad.value,

    fecha_inicio: convertirFecha(fechaInicio.value),
    fecha_fin: convertirFecha(fechaFin.value),

    personas_desayuno: [],
    personas_almuerzo: [],
    personas_merienda: [],
    personas_cena: [],
  }

  // Recorremos todas las personas seleccionadas.
  for (const persona of Object.values(personasSeleccionadas.value)) {

    // Recorremos las comidas de cada persona.
    for (const comida of persona.comidas) {

      // Ejemplo: personas_almuerzo
      const clave = `personas_${comida}`

      // Agregamos el ID de la persona a la comida correspondiente.
      payload[clave].push(persona.id)
    }
  }

  return payload
}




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
  if (creandoPedido.value) return // Aunque el user presione esx o haga clicl fuera del modal durante la petición HTTP, np se cerrará hasta que termine.

  emit('cerrar')
}


/**
 * Agrega, actualiza o quita una persona del pedido.
 *
 * Si comidas es null, eliminamos a la persona.
 * Si comidas es un arreglo, la agregamos o actualizamos.
 */
function actualizarPersona({ persona, comidas }) {
  const seleccion = { ...personasSeleccionadas.value }

  if (comidas === null) {
    delete seleccion[persona.id]
  } else {
    seleccion[persona.id] = {
      ...persona,
      comidas: [...comidas],
    }
  }

  personasSeleccionadas.value = seleccion
}



/**
 * Asigna una comida a todas las personas recibidas.
 *
 * Conserva las comidas que ya estaban seleccionadas
 * y evita duplicados.
 */
function asignarComidaTodos({ personas, comida }) {
  const seleccion = { ...personasSeleccionadas.value }

  for (const persona of personas) {
    const anterior = seleccion[persona.id]

    const comidas = anterior?.comidas ?? []

    seleccion[persona.id] = {
      ...persona,
      comidas: [...new Set([...comidas, comida])],
    }
  }

  personasSeleccionadas.value = seleccion
}



/**
 * Cantidad de personas seleccionadas.
 */
const cantidadPersonas = computed(
  () => Object.keys(personasSeleccionadas.value).length
)

/**
 * Cantidad de comidas seleccionadas entre todas las personas.
 */
const cantidadComidas = computed(
  () =>
    Object.values(personasSeleccionadas.value).reduce(
      (total, persona) => total + persona.comidas.length,
      0
    )
)



/**
 * Valida el formulario y envía el pedido al backend.
 */
async function confirmarPedido() {

  // Evitamos envíos duplicados.
  if (creandoPedido.value) return

  errorCreacion.value = ''

  // Validaciones básicas del formulario.
  if (!formularioValido.value) {
    errorCreacion.value = 'Verificá las fechas y la periodicidad.'
    return
  }

  if (fechaInicio.value < fechaMinima.value) {
    errorCreacion.value = 'La fecha de inicio no puede ser anterior a hoy.'
    return
  }

  if (cantidadComidas.value === 0) {
    errorCreacion.value = 'Seleccioná al menos una comida para alguna persona.'
    return
  }

  creandoPedido.value = true

  try {
    // Construimos el JSON que espera Flask.
    const payload = construirPayload()

    // Enviamos el pedido.
    const respuesta = await crearPedido(payload)

    // Avisamos a PedidosView que la creación fue exitosa.
    emit('creado', respuesta)

  } catch (err) {
    // Mostramos el mensaje devuelto por nuestro cliente HTTP.
    errorCreacion.value =
      err?.detalle ??
      err?.message ??
      'No se pudo crear el pedido.'

  } finally {
    creandoPedido.value = false
  }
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


<template>
  <!-- Fondo oscuro del modal -->
  <div
    class="fondo-modal"
    @click.self="cerrar"
  >

    <!-- Contenido -->
    <section
      class="modal-pedido tarjeta"
      role="dialog"
      aria-modal="true"
      aria-labelledby="titulo-modal-pedido"
    >

      <!-- Encabezado -->
      <header class="encabezado-modal">

        <div>
          <h2 id="titulo-modal-pedido">
            Generar pedido
          </h2>

          <p class="texto-suave">
            Configurá las fechas y seleccioná las personas
            que recibirán comidas.
          </p>
        </div>

        <button
          type="button"
          class="boton-cerrar"
          aria-label="Cerrar formulario"
          @click="cerrar"
        >
          ✕
        </button>

      </header>

      <!-- Formulario -->
      <form class="formulario-pedido" @submit.prevent="confirmarPedido"> <!-- Cdo el user presione el botón de tipo submit, Vue ejecutará nuestra fn sin recargar la página.-->

        <!-- Datos generales -->
        <section class="seccion-formulario">

          <h3>Datos del pedido</h3>

          <div class="campo-formulario">

            <label for="periodicidad">
              Periodicidad
            </label>

            <select
              id="periodicidad"
              v-model="periodicidad"
              required
            >
              <option value="diaria">Diaria</option>
              <option value="semanal">Semanal</option>
              <option value="mensual">Mensual</option>
            </select>

          </div>

          <!-- Fechas -->
          <div class="fila-fechas">

            <div class="campo-formulario">

              <label for="fecha-inicio">
                Fecha de inicio
              </label>

              <input
                id="fecha-inicio"
                v-model="fechaInicio"
                type="date"
                :min="fechaMinima"
                required
              />

            </div>

            <div class="campo-formulario">

              <label for="fecha-fin">
                Fecha de fin
              </label>

              <input
                id="fecha-fin"
                v-model="fechaFin"
                type="date"
                :min="fechaInicio || fechaMinima"
                required
              />

            </div>

          </div>

          <p
            v-if="fechaInicio && fechaFin && fechaFin < fechaInicio"
            class="aviso-error"
          >
            La fecha de fin no puede ser anterior
            a la fecha de inicio.
          </p>

        </section>

        <!-- Selección de personas -->
        <section class="seccion-formulario">

          <h3>Personas a incluir</h3>

          <p class="texto-suave">
            Seleccioná el personal del sector o buscá residentes.
          </p>

          <div class="botones-seleccion">

            <button
              type="button"
              class="boton boton-secundario"
              :aria-expanded="seccionActiva === 'personal'"
              @click="alternarSeccion('personal')"
            >
              Personal del sector a incluir
            </button>

            <button
              type="button"
              class="boton boton-secundario"
              :aria-expanded="seccionActiva === 'residentes'"
              @click="alternarSeccion('residentes')"
            >
              Residentes a incluir
            </button>

          </div>

          <!-- SelectorPersonal.vue -->
          <div
            v-if="seccionActiva === 'personal'"
            class="contenedor-selector"
          >
            <SelectorPersonal
              v-if="sectorId != null"
              :sector-id="sectorId"
              :personas-seleccionadas="personasSeleccionadas" 
              @actualizar-persona="actualizarPersona"
              @asignar-comida-todos="asignarComidaTodos"
            />

            <p v-else class="aviso-error">
              No tenés un sector asignado.
            </p>
          </div>

          <!-- SelectorResidentes.vue -->
          <div
            v-if="seccionActiva === 'residentes'"
            class="contenedor-selector"
          >
            <SelectorResidentes
              :personas-seleccionadas="personasSeleccionadas"
              @actualizar-persona="actualizarPersona"
            />
          </div>

        </section>

        <!-- Resumen -->
        <section class="seccion-formulario resumen-pedido">

          <h3>Resumen</h3>

          <div class="resumen-pedido">
            <p>
              Personas seleccionadas:
              <strong>{{ cantidadPersonas }}</strong>
            </p>

            <p>
              Comidas seleccionadas:
              <strong>{{ cantidadComidas }}</strong>
            </p>
          </div>
        </section>



        <div
          v-if="errorCreacion"
          class="error-creacion"
          role="alert"
        >
          {{ errorCreacion }}
        </div>


        <!-- Acciones -->
        <footer class="acciones-modal">

         <button
            type="button"
            class="boton boton-secundario"
            :disabled="creandoPedido"
            @click="cerrar"
          >
            Cancelar
          </button>

          <button
            type="submit"
            class="boton boton-confirmar"
            :disabled="
              creandoPedido ||
              !formularioValido ||
              cantidadComidas === 0
            "
          >
            {{ creandoPedido ? 'Creando pedido...' : 'Confirmar pedido' }}
          </button>

        </footer>

      </form>

    </section>

  </div>
</template>

<style scoped>
.fondo-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;

  display: flex;
  align-items: center;
  justify-content: center;

  padding: 20px;

  background: rgba(0, 0, 0, 0.55);
}

.modal-pedido {
  width: min(100%, 760px);
  max-height: 90vh;
  overflow-y: auto;

  padding: 28px;
  border-radius: 14px;
}

.encabezado-modal {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;

  margin-bottom: 24px;
}

.encabezado-modal h2 {
  margin: 0 0 8px;
}

.texto-suave {
  margin: 4px 0 12px;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

.boton-cerrar {
  border: none;
  background: transparent;
  color: inherit;

  cursor: pointer;
  font-size: 1.2rem;
  padding: 6px;
}

.formulario-pedido {
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.seccion-formulario {
  padding-bottom: 20px;
  border-bottom: 1px solid var(--borde);
}

.seccion-formulario h3 {
  margin: 0 0 16px;
}

.campo-formulario {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 16px;
}

.campo-formulario label {
  font-weight: 600;
}

.campo-formulario input,
.campo-formulario select {
  width: 100%;
  padding: 10px 12px;

  border: 1px solid var(--borde);
  border-radius: 8px;

  background: var(--fondo, white);
  color: inherit;
}

.fila-fechas {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.botones-seleccion {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 16px;
}

.contenedor-selector {
  margin-top: 20px;
  padding: 18px;

  border: 1px solid var(--borde);
  border-radius: 10px;
}

.contenedor-selector h4 {
  margin: 0 0 12px;
}

.resumen-pedido p {
  margin: 0;
}

.acciones-modal {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.boton-confirmar {
  background: rgb(3, 201, 169);
  color: white;
  border: none;
}

.boton-confirmar:hover:not(:disabled) {
  background: rgb(27, 163, 156);
}

.boton-confirmar:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.aviso-error {
  color: #d9534f;
  font-size: 0.9rem;
}


.resumen-pedido {
  display: flex;
  flex-direction: column;
  gap: 8px;
}



.error-creacion {
  padding: 12px 16px;

  border: 1px solid #ef9a9a;
  border-radius: 8px;

  background: #fff0f0;
  color: #a52a2a;

  font-size: 0.9rem;
  line-height: 1.5;
}

@media (max-width: 600px) {
  .modal-pedido {
    padding: 18px;
    max-height: 95vh;
  }

  .fila-fechas {
    grid-template-columns: 1fr;
  }

  .acciones-modal {
    flex-direction: column;
  }

  .acciones-modal button {
    width: 100%;
  }
}
</style>