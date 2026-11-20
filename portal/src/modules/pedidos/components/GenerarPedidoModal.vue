<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useUsuario } from '@/stores/useUsuario'
import SelectorPersonal from './SelectorPersonal.vue'
import SelectorResidentes from './SelectorResidentes.vue'
import { crearPedidoConPermiso, modificarPedido} from '../services/pedidoService'
import { obtenerCuposDelSector } from '@/modules/cupos/servicio'

import { usePermisoPedido } from '../usePermisoPedido'
import { toRefs } from 'vue'
import { useFormulario } from '@/composables/useFormulario'
import CampoFormulario from '@/componentes/CampoFormulario.vue'

import {
  requerido,
  fecha,
  noPasada,
  noAnteriorA
} from '@/utils/validaciones'


const props = defineProps({
  permiso: {
    type: Object,
    required: true
  },

  pedidoEditar: {
    type: Object,
    default: null
  }
})

// Comunicación con PedidosView.vue
const emit = defineEmits(['cerrar', 'creado'])

const {
  valores,
  errores,
  enviando,
  enviar
} = useFormulario(
  {
    periodicidad: 'diaria',
    fecha_inicio: '',
    fecha_fin: ''
  },
  {
    periodicidad: [
      requerido('Seleccioná una periodicidad.'),

      valor =>
        ['diaria', 'semanal', 'mensual'].includes(valor)
          ? null
          : 'La periodicidad no es válida.'
    ],

    fecha_inicio: props.pedidoEditar ? [] : [
      requerido('Seleccioná la fecha de inicio.'),
      fecha(),
      noPasada()
    ],

    fecha_fin: props.pedidoEditar ? [] : [
      requerido('Seleccioná la fecha de fin.'),
      fecha(),
      noAnteriorA('fecha_inicio')
    ]
  },
  {
    reglasGenerales: [
      () =>
        cantidadComidas.value === 0
          ? 'Seleccioná al menos una comida para alguna persona.'
          : null
    ]
  }
)

const {
  periodicidad,
  fecha_inicio: fechaInicio,
  fecha_fin: fechaFin
} = toRefs(valores)

const creandoPedido = enviando
const {
  enGracia,
  vencido,
  fechaNoHabilitada,
  restante,
  cancelar,
  marcarConsumido
} = usePermisoPedido(props.permiso, fechaInicio)




const { sectorId } = useUsuario()


// Sección que se está mostrando.
const seccionActiva = ref(null)

const personasSeleccionadas = ref({})


// Cupos asignados al sector del Jefe de Servicio.
const cupos = ref([])

// Indica si estamos consultando los cupos.
const cargandoCupos = ref(false)

/**
 * Obtiene los cupos del sector desde el backend.
 */
async function cargarCupos() {
  cargandoCupos.value = true

  try {
    cupos.value = await obtenerCuposDelSector()
  } catch (error) {
    // El cliente HTTP ya maneja los mensajes de error.
  } finally {
    cargandoCupos.value = false
  }
}




/**
 * Precarga las fechas, periodicidad y solicitudes de un pedido
 * existente para permitir su modificación.
 *
 * No modifica el pedido original; únicamente inicializa los
 * valores del formulario.
 */
function precargarPedido() {
  if (!props.pedidoEditar) return

  const pedido = props.pedidoEditar

  periodicidad.value = pedido.periodicidad?.toLowerCase() ?? 'diaria'

  fechaInicio.value = pedido.fecha_inicio?.slice(0, 10) ?? ''

  fechaFin.value =
    pedido.fecha_fin?.slice(0, 10) || fechaInicio.value

  const seleccion = {}

  for (const solicitud of pedido.solicitudes ?? []) {
    const id = solicitud.id_personal
    const comida = solicitud.tipo_comida?.toLowerCase()

    if (!seleccion[id]) {
      seleccion[id] = {
        id,
        nombre: solicitud.nombre,
        apellido: solicitud.apellido,
        dni: solicitud.dni,
        comidas: []
      }
    }

    if (comida && !seleccion[id].comidas.includes(comida)) {
      seleccion[id].comidas.push(comida)
    }
  }

  personasSeleccionadas.value = seleccion
}



/**
 * Calcula la primera fecha habilitada cuando se abrió
 * el formulario, considerando el horario de corte argentino.
 *
 * El valor permanece estable durante toda la operación.
 * Flask vuelve a comprobar las fechas al guardar.
 */
const fechaMinima = computed(() => {
  const apertura = new Date(props.permiso.fecha_apertura)

  const partes = new Intl.DateTimeFormat('en-US', {
    timeZone: 'America/Argentina/Buenos_Aires',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hourCycle: 'h23'
  }).formatToParts(apertura)

  const valor = (tipo) =>
    partes.find((parte) => parte.type === tipo)?.value

  const fechaApertura = [
    valor('year'),
    valor('month'),
    valor('day')
  ].join('-')

  const horaApertura = [
    valor('hour'),
    valor('minute'),
    valor('second')
  ].join(':')

  const horaCorte = props.permiso.fecha_corte.slice(11, 19)

  const fecha = new Date(`${fechaApertura}T12:00:00Z`)

  fecha.setUTCDate(
    fecha.getUTCDate() + (horaApertura <= horaCorte ? 1 : 2)
  )

  return fecha.toISOString().slice(0, 10)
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
   // Al modificar, conservamos las fechas originales del pedido.
  // Al crear, utilizamos las fechas seleccionadas en el formulario.
  const inicio = props.pedidoEditar
    ? props.pedidoEditar.fecha_inicio?.slice(0, 10)
    : fechaInicio.value

  const fin = props.pedidoEditar
    ? props.pedidoEditar.fecha_fin?.slice(0, 10) || inicio
    : fechaFin.value

  const payload = {
    periodicidad: periodicidad.value,

    fecha_inicio: convertirFecha(inicio),
    fecha_fin: convertirFecha(fin),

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
 * Cierra el formulario y cancela su autorización temporal,
 * siempre que no haya una petición de guardado en curso.
 */
function cerrar() {
  if (creandoPedido.value) return // Aunque el user presione esx o haga clicl fuera del modal durante la petición HTTP, np se cerrará hasta que termine.

  cancelar()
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
  if ( creandoPedido.value || vencido.value || fechaNoHabilitada.value) {
      return
    }

  try {
    const enviado = await enviar(async () => {

      const payload = construirPayload()

      if (props.pedidoEditar) {
        await modificarPedido(
          props.pedidoEditar.id,
          payload,
          props.permiso.token
        )
      } else {
        await crearPedidoConPermiso(
          payload,
          props.permiso.token
        )
      }
    })

    if (enviado) {
      marcarConsumido()
      emit('creado')
    }

  } catch (err) {
    // El interceptor HTTP ya mostró el error general.
    // No cerramos el modal si el pedido no se creó.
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


/**
 * Cierra el formulario cuando termina el período de gracia.
 * Los cambios que no se hayan guardado se descartan.
 */
watch(vencido, (yaVencio) => {
  if (yaVencio && !creandoPedido.value) {
    cerrar()
  }
})

onMounted(() => {
 // Lo q pasa acá es que addEventListener registra una función que se va a ejecutar cdo ocurra un evento.
 // Ese evento es 'keydown' -> el user presiona una tecla.
 // Y esa función es manejarTecla
  precargarPedido()
  cargarCupos()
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
            {{ pedidoEditar ? 'Modificar pedido' : 'Generar pedido' }}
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


      <!-- Advertencia durante los diez minutos adicionales -->
      <div
        v-if="enGracia"
        class="aviso-corte"
        role="alert"
      >
        ⚠️ El horario de corte ya pasó.

        Tenés hasta diez minutos después del corte
        para guardar tus cambios.

        <strong>Tiempo restante: {{ restante }}</strong>
      </div>

      <!-- Fecha que ya estaba cerrada al abrir el formulario -->
      <div
        v-if="fechaNoHabilitada"
        class="aviso-corte"
        role="alert"
      >
        ⚠️ La fecha seleccionada ya tenía el horario de corte
        vencido cuando abriste el formulario.

        Seleccioná otra fecha disponible.
      </div>

      <!-- Formulario -->
      <form
        class="formulario-pedido"
        @submit.prevent="confirmarPedido"
        novalidate
      >

        <!-- Datos generales -->
        <section class="seccion-formulario">

          <h3>Datos del pedido</h3>

          <!-- Periodicidad -->
          <CampoFormulario
            id="periodicidad"
            etiqueta="Periodicidad"
            :error="errores.periodicidad"
            v-slot="{ aria }"
          >
            <select
              id="periodicidad"
              v-model="periodicidad"
              v-bind="aria"
            >
              <option value="diaria">Diaria</option>
              <option value="semanal">Semanal</option>
              <option value="mensual">Mensual</option>
            </select>
          </CampoFormulario>


          <!-- Fechas: solo visibles al crear pedidos -->
          <div v-if="!pedidoEditar" class="fila-fechas">

            <!-- Fecha de inicio -->
            <CampoFormulario
              id="fecha_inicio"
              etiqueta="Fecha de inicio"
              :error="errores.fecha_inicio"
              v-slot="{ aria }"
            >
              <input
                id="fecha_inicio"
                v-model="fechaInicio"
                v-bind="aria"
                type="date"
                :min="fechaMinima"
                :disabled="Boolean(pedidoEditar)"
              />
            </CampoFormulario>

            <!-- Fecha de fin -->
            <CampoFormulario
              id="fecha_fin"
              etiqueta="Fecha de fin"
              :error="errores.fecha_fin"
              v-slot="{ aria }"
            >
              <input
                id="fecha_fin"
                v-model="fechaFin"
                v-bind="aria"
                type="date"
                :min="fechaInicio || fechaMinima"
              />
            </CampoFormulario>

          </div>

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

          <!-- Cupos del sector -->
          <div class="cupos-sector">

            <h4>Cupos asignados al sector</h4>

            <p v-if="cargandoCupos" class="texto-suave">
              Cargando cupos...
            </p>

            <p v-else-if="cupos.length === 0" class="texto-suave">
              No hay cupos disponibles para mostrar.
            </p>

            <div v-else class="lista-cupos">

              <div
                v-for="cupo in cupos"
                :key="cupo.id"
                class="cupo-item"
              >
                <span>{{ cupo.comida }}</span>
                <strong>{{ cupo.cantidad }}</strong>
              </div>

            </div>

          </div>

          <!-- Personas incluidas en el pedido -->
          <div
            v-if="pedidoEditar && cantidadPersonas > 0"
            class="personas-incluidas"
          >
            <h4>Personas incluidas actualmente</h4>

            <div
              v-for="persona in Object.values(personasSeleccionadas)"
              :key="persona.id"
              class="persona-incluida"
            >
              <div>
                <strong>
                  {{ persona.apellido }}, {{ persona.nombre }}
                </strong>

                <p>
                  Comidas:
                  {{ persona.comidas.join(', ') }}
                </p>
              </div>

              <button
                type="button"
                class="boton boton-secundario"
                @click="actualizarPersona({ persona, comidas: null })"
              >
                Quitar
              </button>
            </div>
          </div>

        </section>

        <!-- Errores generales de validación -->
        <div
          v-if="errores.general"
          class="error-creacion"
          role="alert"
        >
          {{ errores.general }}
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
            class="boton boton-primario"
            :disabled="
              creandoPedido ||
              vencido ||
              fechaNoHabilitada
            "
          >
            {{
              creandoPedido
                ? 'Guardando...'
                : pedidoEditar
                  ? 'Guardar cambios'
                  : 'Confirmar pedido'
            }}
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

  background: color-mix(in srgb, var(--tinta) 52%, transparent);
  backdrop-filter: blur(4px);
}

.modal-pedido {
  width: min(100%, 760px);
  max-height: 90vh;
  overflow-y: auto;

  padding: 28px;
  border-radius: var(--radio);
  background: var(--superficie);
  color: var(--texto);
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
  color: var(--texto);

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
  border-radius: var(--radio-chico);

  background: var(--superficie);
  color: var(--texto);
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
  border-radius: var(--radio-chico);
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

.aviso-error {
  color: var(--rechazado);
  font-size: 0.9rem;
}


.resumen-pedido {
  display: flex;
  flex-direction: column;
  gap: 8px;
}


.cupos-sector {
  margin-top: 16px;
}

.lista-cupos {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
  margin-top: 12px;
}

.cupo-item {
  display: flex;
  justify-content: space-between;
  align-items: center;

  padding: 12px;

  background: var(--superficie);
  border: 1px solid var(--borde);
  border-radius: var(--radio-chico);
}

@media (max-width: 600px) {
  .lista-cupos {
    grid-template-columns: 1fr;
  }
}

.personas-incluidas {
  margin-top: 20px;
}

.persona-incluida {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;

  padding: 12px;
  margin-top: 8px;

  border: 1px solid var(--borde);
  border-radius: 8px;
}



.error-creacion {
  padding: 12px 16px;

  border: 1px solid var(--rechazado);
  border-radius: var(--radio-chico);

  background: var(--rechazado-fondo);
  color: var(--rechazado);

  font-size: 0.9rem;
  line-height: 1.5;
}


/* Advertencias relacionadas con el horario de corte. */
.aviso-corte {
  padding: 12px;
  margin: 12px 0;

  border: 1px solid var(--borde);
  border-radius: 8px;

  color: var(--texto);
  background: var(--superficie-suave);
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