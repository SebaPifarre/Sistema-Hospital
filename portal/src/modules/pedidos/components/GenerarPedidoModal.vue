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

import { obtenerTiposDeMenu } from '@/modules/personal/services/personalService'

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
  },
  errorEditarExistente: {
    type: String,
    default: ''
  }
})

// Comunicación con PedidosView.vue
const emit = defineEmits(['cerrar', 'creado', 'editar-existente'])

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

      /** Valida que la periodicidad sea diaria, semanal o mensual. */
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
      /** Exige al menos una comida asignada a alguna persona. */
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


// Conflictos devueltos por Flask: fecha y ID de cada pedido que ya existe.
const pedidosExistentes = ref([])

const mostrarDetalle = ref(false)
/** Cuenta las personas seleccionadas para cada tipo de comida en la vista previa. */
const comidasDelDetalle = computed(() => {
  const conteo = {
    desayuno: 0,
    almuerzo: 0,
    merienda: 0,
    cena: 0,
  }

  for (const persona of Object.values(personasSeleccionadas.value)) {
    for (const comida of persona.comidas) {
      if (comida in conteo) {
        conteo[comida]++
      }
    }
  }

  return conteo
})

/**
 * Formatea una fecha para mostrarla en el resumen del pedido.
 *
 * @param {string} fecha Fecha en formato YYYY-MM-DD.
 * @returns {string} Fecha en formato DD/MM/YYYY o una cadena vacía si falta.
 */
function mostrarFecha(fecha) {
  if (!fecha) return ''

  const [anio, mes, dia] = fecha.split('-')
  return `${dia}/${mes}/${anio}`
}

const { sectorId } = useUsuario()


// Sección que se está mostrando.
const seccionActiva = ref(null)

const personasSeleccionadas = ref({})

// Controla si el calendario está desplegado.
const mostrarCalendario = ref(false)


// Fechas que el usuario decidió excluir.
const fechasExcluidas = ref([])


/** Enumera en UTC los días entre el inicio y el fin del período, ambos inclusive. */
const fechasDelPeriodo = computed(() => {
  if (!fechaInicio.value || !fechaFin.value) return []

  if (fechaFin.value < fechaInicio.value) return []

  const fechas = []

  const actual = new Date(`${fechaInicio.value}T12:00:00Z`)
  const fin = new Date(`${fechaFin.value}T12:00:00Z`)

  while (actual <= fin) {
    fechas.push(actual.toISOString().slice(0, 10))

    actual.setUTCDate(actual.getUTCDate() + 1)
  }

  return fechas
})


/**
 * Excluye un día del pedido o lo vuelve a incluir si ya estaba excluido.
 *
 * @param {string} fecha Día del período en formato YYYY-MM-DD.
 */
function alternarFecha(fecha) {
  if (fechasExcluidas.value.includes(fecha)) {
    fechasExcluidas.value = fechasExcluidas.value.filter(
      f => f !== fecha
    )
  } else {
    fechasExcluidas.value.push(fecha)
  }
}


/** Devuelve los días del período que siguen incluidos en el pedido. */
const fechasIncluidas = computed(() =>
  fechasDelPeriodo.value.filter(
    fecha => !fechasExcluidas.value.includes(fecha)
  )
)


/** Arma los meses del calendario con semanas que comienzan el lunes y marca los días del período. */
const mesesCalendario = computed(() => {
  const meses = {}

  for (const fecha of fechasDelPeriodo.value) {
    const [anio, mes] = fecha.split('-')

    const clave = `${anio}-${mes}`

    if (!meses[clave]) {
      const primerDia = new Date(`${clave}-01T12:00:00Z`)

      // 0 = lunes, 6 = domingo.
      const desplazamiento = (primerDia.getUTCDay() + 6) % 7

      meses[clave] = {
        nombre: new Intl.DateTimeFormat('es-AR', {
          month: 'long',
          year: 'numeric',
          timeZone: 'UTC'
        }).format(primerDia),

        dias: [
          ...Array(desplazamiento).fill(null)
        ]
      }
    }
  }

  for (const [clave, mes] of Object.entries(meses)) {
    const [anio, numeroMes] = clave.split('-').map(Number)

    const cantidadDias = new Date(
      Date.UTC(anio, numeroMes, 0)
    ).getUTCDate()

    for (let dia = 1; dia <= cantidadDias; dia++) {
      const fecha = `${clave}-${String(dia).padStart(2, '0')}`

      mes.dias.push({
        fecha,
        numero: dia,
        habilitado: fechasDelPeriodo.value.includes(fecha)
      })
    }
  }

  return Object.values(meses)
})

/** Limpia las exclusiones y pliega el calendario cuando cambian el rango o la periodicidad. */
watch([fechaInicio, fechaFin, periodicidad], () => {
  fechasExcluidas.value = []
  pedidosExistentes.value = []
  mostrarCalendario.value = false
})

// Los conflictos anteriores dejan de corresponder si se excluye/incluye otro día.
watch(fechasExcluidas, () => {
  pedidosExistentes.value = []
}, { deep: true })

// Cupos asignados al sector del Jefe de Servicio.
const cupos = ref([])

const menus = ref([])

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
 * Obtiene los tipos de menú disponibles.
 */
async function cargarMenus() {
  try {
    menus.value = await obtenerTiposDeMenu()
  } catch (error) {
    // Los errores ya se notifican mediante el cliente HTTP.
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
        menu_id: solicitud.id_menu,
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

  /** Extrae el valor de una parte de la fecha u hora de apertura formateada. */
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

    fechas_excluidas: props.pedidoEditar
      ? []
      : fechasExcluidas.value.map(fecha => convertirFecha(fecha)),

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
 * Calcula las solicitudes seleccionadas, agrupadas
 * por tipo de comida y tipo de menú.
 */
const totalesPorComida = computed(() => {

  const totales = {
    desayuno: { total: 0, porMenu: {} },
    almuerzo: { total: 0, porMenu: {} },
    merienda: { total: 0, porMenu: {} },
    cena: { total: 0, porMenu: {} }
  }

  for (const persona of Object.values(personasSeleccionadas.value)) {

    const menuId = persona.menu_id

    for (const comida of persona.comidas) {

      const resumen = totales[comida]

      if (!resumen) continue

      resumen.total++

      resumen.porMenu[menuId] =
        (resumen.porMenu[menuId] ?? 0) + 1
    }
  }

  return totales
})


/**
 * Obtiene el nombre de un tipo de menú a partir de su ID.
 */
function nombreMenu(menuId) {
  const menu = menus.value.find(
    m => Number(m.id) === Number(menuId)
  )

  return menu?.nombre ?? 'Menú no disponible'
}




/**
 * Calcula cuántas solicitudes quedan dentro del cupo
 * y cuántas lo exceden, para cada tipo de comida.
 *
 * Es una estimación para mostrar durante la carga.
 */
const resumenCupos = computed(() => {

  const resumen = {}

  for (const [comida, datos] of Object.entries(totalesPorComida.value)) {

    // Buscamos el cupo correspondiente a esta comida.
    const cupo = cupos.value.find(
      c => c.comida.toLowerCase() === comida
    )

    // Si no hay un cupo cargado, no podemos estimar la clasificación.
    if (!cupo) {
      resumen[comida] = {
        cupo: null,
        total: datos.total,
        regulares: null,
        excepciones: null
      }
      continue
    }

    const cantidadCupo = cupo.cantidad

    resumen[comida] = {
      cupo: cantidadCupo,
      total: datos.total,
      regulares: Math.min(datos.total, cantidadCupo),
      excepciones: Math.max(datos.total - cantidadCupo, 0)
    }
  }

  return resumen
})


/**
 * Valida el formulario y envía el pedido al backend.
 */
async function confirmarPedido() {
  if ( creandoPedido.value || vencido.value || fechaNoHabilitada.value) {
      return
    }

  pedidosExistentes.value = []

  try {
    /** Envía los datos validados con el permiso temporal para crear o modificar el pedido. */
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
    // Un conflicto de fechas se muestra dentro del formulario con enlaces a los pedidos.
    if (!props.pedidoEditar && err?.status === 409 && err?.codigo === 'PEDIDOS_EXISTENTES') {
      pedidosExistentes.value = err.conflictos ?? []
    }
    // Los demás errores los continúa manejando el cliente HTTP centralizado.
  }
}


/** Valida el permiso, las fechas incluidas y el formulario antes de abrir la vista previa. */
async function revisarPedido() {
  if (
    creandoPedido.value ||
    vencido.value ||
    fechaNoHabilitada.value
  ) {
    return
  }

  if (!props.pedidoEditar && fechasIncluidas.value.length === 0) {
    errores.value = {
      ...errores.value,
      general: 'Tenés que incluir al menos un día en el pedido.',
    }
    return
  }

  // Validamos el formulario sin enviar una petición a Flask.
  /** Abre la vista previa si el formulario supera la validación. */
  await enviar(async () => {
    mostrarDetalle.value = true
  })
}


/** Cierra la vista previa y vuelve al formulario con la selección actual. */
function cancelarDetalle() {
  mostrarDetalle.value = false
}

/** Cierra la vista previa y confirma el pedido si no hay un envío en curso. */
async function aceptarDetalle() {
  if (creandoPedido.value) return

  mostrarDetalle.value = false

  // Reutilizamos exactamente la lógica de guardado existente.
  await confirmarPedido()
}



/**
 * Permite cerrar el modal utilizando Escape.
 */
function manejarTecla(evento) {
  if (evento.key !== 'Escape') return

  if (mostrarDetalle.value) {
    cancelarDetalle()
    return
  }

  cerrar()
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

/** Precarga el pedido a editar, consulta cupos y menús y registra el evento de teclado. */
onMounted(() => {
 // Lo q pasa acá es que addEventListener registra una función que se va a ejecutar cdo ocurra un evento.
 // Ese evento es 'keydown' -> el user presiona una tecla.
 // Y esa función es manejarTecla
  precargarPedido()
  cargarCupos()
  cargarMenus() 

  window.addEventListener('keydown', manejarTecla) 
})

/** Retira el evento de teclado al desmontar el formulario. */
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

      <!-- Pedidos ya registrados: nunca se creó parcialmente el rango solicitado. -->
      <div v-if="pedidosExistentes.length" class="error-creacion" role="alert">
        <strong>Ya existen pedidos para algunas fechas</strong>
        <p>No se registró ningún pedido nuevo. Podés abrir uno existente para editarlo.</p>
        <div v-for="conflicto in pedidosExistentes" :key="`${conflicto.fecha}-${conflicto.request_id}`" class="pedido-existente">
          <span>{{ mostrarFecha(conflicto.fecha) }} · Pedido #{{ conflicto.request_id }}</span>
          <button type="button" class="boton boton-secundario" :disabled="creandoPedido"
            @click="emit('editar-existente', conflicto.request_id)">
            Editar pedido
          </button>
        </div>
        <p v-if="errorEditarExistente" role="alert">{{ errorEditarExistente }}</p>
      </div>

      <!-- Formulario -->
      <form
        class="formulario-pedido"
        @submit.prevent="revisarPedido"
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


          <!-- Exclusión de días -->
          <div
            v-if="
              !pedidoEditar &&
              ['semanal', 'mensual'].includes(periodicidad) &&
              fechasDelPeriodo.length > 0
            "
            class="exclusion-dias"
          >

            <!-- Botón para desplegar el calendario -->
            <button
              type="button"
              class="boton boton-secundario"
              :aria-expanded="mostrarCalendario"
              @click="mostrarCalendario = !mostrarCalendario"
            >
              <span aria-hidden="true">▦</span>
              {{ mostrarCalendario ? 'Ocultar calendario' : 'Excluir días' }}
            </button>

            <!-- Calendario desplegable -->
            <div
              v-if="mostrarCalendario"
              class="contenedor-calendario"
            >

              <p class="texto-suave">
                Seleccioná las fechas que no querés incluir en el pedido.
              </p>

              <div class="calendarios">

                <div
                  v-for="mes in mesesCalendario"
                  :key="mes.nombre"
                  class="mes-calendario"
                >

                  <h4>{{ mes.nombre }}</h4>

                  <!-- Encabezados de los días -->
                  <div class="grilla-calendario">

                    <span
                      v-for="dia in ['L', 'M', 'M', 'J', 'V', 'S', 'D']"
                      :key="dia"
                      class="dia-semana"
                    >
                      {{ dia }}
                    </span>

                    <!-- Fechas -->
                    <template
                      v-for="(dia, indice) in mes.dias"
                      :key="indice"
                    >

                      <span
                        v-if="dia === null"
                        class="dia-vacio"
                      ></span>

                      <button
                        v-else
                        type="button"
                        class="dia-calendario"
                        :class="{
                          'dia-incluido':
                            dia.habilitado &&
                            !fechasExcluidas.includes(dia.fecha),

                          'dia-excluido':
                            dia.habilitado &&
                            fechasExcluidas.includes(dia.fecha)
                        }"
                        :disabled="!dia.habilitado"
                        :aria-pressed="
                          dia.habilitado &&
                          !fechasExcluidas.includes(dia.fecha)
                        "
                        :aria-label="dia.fecha"
                        @click="alternarFecha(dia.fecha)"
                      >
                        {{ dia.numero }}
                      </button>

                    </template>

                  </div>

                </div>

              </div>

              <!-- Resumen de fechas -->
              <div class="resumen-fechas">

                <span class="contador-incluidos">
                  <span aria-hidden="true">●</span>
                  {{ fechasIncluidas.length }} días incluidos
                </span>

                <span class="contador-excluidos">
                  <span aria-hidden="true">○</span>
                  {{ fechasExcluidas.length }} días excluidos
                </span>

              </div>

              <p
                v-if="fechasIncluidas.length === 0"
                class="aviso-error"
              >
                Debés incluir al menos un día para crear el pedido.
              </p>

            </div>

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

          <!-- Cupos y totales dinámicos -->
          <div class="resumen-cupos">

            <h4>Cupos y totales por comida</h4>

            <div class="tabla-cupos-contenedor">
              <table class="tabla-cupos">

                <thead>
                  <tr>
                    <th>Comida</th>
                    <th>Total de solicitudes</th>
                    <th>Cupo</th>
                    <th>Regulares</th>
                    <th>Excepciones</th>
                    <th>Ocupación</th>
                  </tr>
                </thead>

                <tbody>
                  <tr
                    v-for="(datos, comida) in resumenCupos"
                    :key="comida"
                  >

                    <!-- Comida y desglose por menú -->
                    <td class="celda-comida">

                      <strong class="nombre-comida">
                        {{ comida }}
                      </strong>

                      <div
                        v-if="datos.total > 0"
                        class="menus-comida"
                      >
                        <span
                          v-for="(cantidad, menuId) in totalesPorComida[comida].porMenu"
                          :key="menuId"
                        >
                          {{ nombreMenu(menuId) }}: {{ cantidad }}
                        </span>
                      </div>

                    </td>

                    <!-- Total -->
                    <td>
                      <strong>{{ datos.total }}</strong>
                    </td>

                    <!-- Cupo -->
                    <td>
                      <span class="badge-cupo">
                        {{ datos.cupo ?? '—' }}
                      </span>
                    </td>

                    <!-- Regulares -->
                    <td>
                      <span class="badge-regular">
                        {{ datos.regulares ?? '—' }}
                      </span>
                    </td>

                    <!-- Excepciones -->
                    <td>
                      <span class="badge-excepcion">
                        {{ datos.excepciones ?? '—' }}
                      </span>
                    </td>

                    <!-- Ocupación -->
                    <td>
                      <div class="ocupacion">

                        <div class="barra-ocupacion">
                          <div
                            class="barra-progreso"
                            :class="{
                              'barra-excedida': datos.excepciones > 0
                            }"
                            :style="{
                              width: datos.cupo == null
                                ? '0%'
                                : datos.cupo > 0
                                  ? `${Math.min((datos.total / datos.cupo) * 100, 100)}%`
                                  : datos.total > 0 ? '100%' : '0%'
                            }"
                          ></div>
                        </div>

                        <span>
                          {{ datos.cupo == null
                            ? '—'
                            : datos.cupo > 0
                              ? `${Math.round((datos.total / datos.cupo) * 100)}%`
                              : '—'
                          }}
                        </span>

                      </div>
                    </td>

                  </tr>
                </tbody>

              </table>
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

    <!-- Confirmación previa del pedido -->
    <div
      v-if="mostrarDetalle"
      class="fondo-detalle"
      @click.self="cancelarDetalle"
    >
      <section
        class="modal-detalle tarjeta"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-detalle"
      >

        <header class="encabezado-detalle">
          <div>
            <h3 id="titulo-detalle">
              {{ pedidoEditar ? 'Revisar modificación' : 'Revisar pedido' }}
            </h3>

            <p class="texto-suave">
              {{
                pedidoEditar
                  ? 'Se guardarán los siguientes cambios.'
                  : 'Se crearán pedidos con los siguientes datos.'
              }}
            </p>
          </div>

          <button
            type="button"
            class="boton-cerrar"
            aria-label="Cerrar detalle"
            @click="cancelarDetalle"
          >
            &times;
          </button>
        </header>

        <!-- Información general -->
        <div class="datos-detalle">

          <div>
            <span>Periodicidad</span>
            <strong class="texto-capitalizado">
              {{ periodicidad }}
            </strong>
          </div>

          <div>
            <span>Período</span>
            <strong>
              {{ mostrarFecha(fechaInicio) }}
              -
              {{ mostrarFecha(fechaFin) }}
            </strong>
          </div>

          <div>
            <span>Personas</span>
            <strong>{{ cantidadPersonas }}</strong>
          </div>

          <div>
            <span>Comidas por día</span>
            <strong>{{ cantidadComidas }}</strong>
          </div>

        </div>

        <!-- Desglose por comida -->
        <h4>Distribución diaria</h4>

        <div class="tabla-detalle">
          <div
            v-for="(cantidad, comida) in comidasDelDetalle"
            :key="comida"
            class="fila-detalle"
          >
            <span class="texto-capitalizado">{{ comida }}</span>
            <strong>{{ cantidad }}</strong>
          </div>
        </div>

        <!-- Fechas que se crearán -->
        <template v-if="!pedidoEditar">

          <h4>
            Fechas incluidas
            <span class="cantidad-fechas">
              ({{ fechasIncluidas.length }})
            </span>
          </h4>

          <div class="lista-fechas-detalle">
            <div
              v-for="fecha in fechasIncluidas"
              :key="fecha"
              class="fecha-detalle"
            >
              <span>{{ mostrarFecha(fecha) }}</span>
              <span class="texto-suave">
                {{ cantidadComidas }} comidas
              </span>
            </div>
          </div>

          <p
            v-if="fechasExcluidas.length"
            class="texto-suave detalle-excluidas"
          >
            {{ fechasExcluidas.length }}
            {{
              fechasExcluidas.length === 1
                ? 'día excluido'
                : 'días excluidos'
            }}
          </p>

        </template>

        <p class="aviso-detalle">
          {{
            pedidoEditar
              ? 'Al aceptar, se guardarán los cambios del pedido.'
              : 'Al aceptar, se registrará un pedido por cada fecha incluida.'
          }}
        </p>

        <!-- Acciones -->
        <footer class="acciones-detalle">

          <button
            type="button"
            class="boton boton-secundario"
            :disabled="creandoPedido"
            @click="cancelarDetalle"
          >
            Cancelar
          </button>

          <button
            type="button"
            class="boton boton-primario"
            :disabled="creandoPedido || vencido || fechaNoHabilitada"
            @click="aceptarDetalle"
          >
            Aceptar
          </button>

        </footer>

      </section>
</div>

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


/* CONTENEDOR GENERAL */

.resumen-cupos {
  margin-top: 16px;
  padding: 14px;

  background: var(--superficie-suave);
  border: 1px solid var(--borde);
  border-radius: 12px;
  border-left: 4px solid #16789e;
}

.resumen-cupos h4 {
  margin: 0 0 12px;
  padding-bottom: 10px;

  font-size: 1rem;
  font-weight: 700;
  color: var(--texto);
}


/* CONTENEDOR DE TABLA */

.tabla-cupos-contenedor {
  width: 100%;
  overflow-x: auto;

  border: 1px solid var(--borde);
  border-radius: 10px;

  background: var(--superficie);
}


/* TABLA */

.tabla-cupos {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.8rem;
  color: var(--texto);
}

.tabla-cupos thead {
  background: #1e3a5f;
  color: #fff;
}

.tabla-cupos th {
  padding: 10px 12px;
  text-align: center;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}

.tabla-cupos th:first-child {
  text-align: left;
}

.tabla-cupos td {
  padding: 10px 12px;

  text-align: center;
  vertical-align: middle;

  border-bottom: 1px solid var(--borde);
}

.tabla-cupos tbody tr:last-child td {
  border-bottom: none;
}


/* COMIDA */

.celda-comida {
  text-align: left !important;
}

.nombre-comida {
  text-transform: capitalize;
  font-size: 0.85rem;
  font-weight: 700;
}


/* DESGLOSE POR MENÚ */

.menus-comida {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;

  margin-top: 5px;

  font-size: 0.72rem;
  color: var(--texto-suave);
}


/* BADGES */

.badge-cupo,
.badge-regular,
.badge-excepcion {
  display: inline-block;

  min-width: 30px;
  padding: 4px 10px;

  border-radius: 7px;

  text-align: center;
  font-weight: 700;
}

.badge-cupo {
  background: #dbeafe;
  color: #1e3a5f;
}

.badge-regular {
  background: #dcfce7;
  color: #166534;
}

.badge-excepcion {
  background: #ffedd5;
  color: #9a3412;
}


/* OCUPACIÓN */

.ocupacion {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
}

.barra-ocupacion {
  width: 100px;
  height: 8px;

  background: var(--borde);
  border-radius: 10px;

  overflow: hidden;
}

.barra-progreso {
  height: 100%;
  background: #26936b;
  border-radius: 10px;

  transition: width 0.2s ease;
}

.barra-excedida {
  background: #e69a28;
}

.ocupacion span {
  min-width: 35px;
  font-size: 0.75rem;
  font-weight: 600;
}


/* ACLARACIÓN */

.aclaracion-cupos {
  margin: 10px 0 0;

  font-size: 0.72rem;
  color: var(--texto-suave);
}


/* RESPONSIVE */

@media (max-width: 700px) {
  .tabla-cupos {
    min-width: 650px;
  }

  .resumen-cupos {
    padding: 10px;
  }
}



/* Fondo del detalle */
.fondo-detalle {
  position: fixed;
  inset: 0;
  z-index: 1100;

  display: flex;
  align-items: center;
  justify-content: center;

  padding: 16px;
  background: color-mix(in srgb, var(--tinta) 55%, transparent);
}

/* Ventana compacta */
.modal-detalle {
  width: min(100%, 440px);
  max-height: 85vh;
  overflow-y: auto;

  padding: 22px;

  border: 1px solid var(--borde);
  border-radius: 12px;

  background: var(--superficie);
  color: var(--texto);
}

.encabezado-detalle {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;

  margin-bottom: 16px;
}

.encabezado-detalle h3 {
  margin: 0 0 6px;
  font-size: 1.15rem;
}

/* Datos generales */
.datos-detalle {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;

  padding: 14px;
  margin-bottom: 18px;

  background: var(--superficie-suave);
  border: 1px solid var(--borde);
  border-radius: 8px;
}

.datos-detalle > div {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}

.datos-detalle span {
  color: var(--texto-suave);
  font-size: 0.75rem;
}

.datos-detalle strong {
  font-size: 0.85rem;
}

.modal-detalle h4 {
  margin: 16px 0 10px;
  font-size: 0.9rem;
}

.texto-capitalizado {
  text-transform: capitalize;
}

/* Desglose de comidas */
.tabla-detalle {
  border: 1px solid var(--borde);
  border-radius: 8px;
  overflow: hidden;
}

.fila-detalle {
  display: flex;
  align-items: center;
  justify-content: space-between;

  padding: 9px 12px;
  font-size: 0.85rem;
}

.fila-detalle + .fila-detalle {
  border-top: 1px solid var(--borde);
}

/* Fechas */
.cantidad-fechas {
  color: var(--texto-suave);
  font-weight: 400;
}

.lista-fechas-detalle {
  max-height: 160px;
  overflow-y: auto;

  border: 1px solid var(--borde);
  border-radius: 8px;
}

.fecha-detalle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;

  padding: 8px 12px;
  font-size: 0.8rem;
}

.fecha-detalle + .fecha-detalle {
  border-top: 1px solid var(--borde);
}

.fecha-detalle .texto-suave {
  margin: 0;
  white-space: nowrap;
}

.detalle-excluidas {
  margin-top: 10px;
  font-size: 0.8rem;
}

/* Aviso y botones */
.aviso-detalle {
  margin: 18px 0;
  font-size: 0.8rem;
  color: var(--texto-suave);
}

.acciones-detalle {
  display: flex;
  justify-content: flex-end;
  gap: 10px;

  padding-top: 14px;
  border-top: 1px solid var(--borde);
}

@media (max-width: 420px) {
  .datos-detalle {
    grid-template-columns: 1fr;
  }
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
  display: flex;
  flex-direction: column;
  gap: 18px;

  padding: 22px 24px;
  margin-bottom: 28px;

  border: 1px solid var(--rechazado);
  border-left: 4px solid var(--rechazado);
  border-radius: var(--radio-chico);

  background: var(--rechazado-fondo);
  color: var(--rechazado);

  font-size: 0.9rem;
  line-height: 1.5;
}

/* Título del mensaje */
.error-creacion strong {
  display: block;
  font-weight: 700;
}

/* Descripción */
.error-creacion p {
  margin: 0;
}

/* Fecha ocupada y botón de edición */
.pedido-existente {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;

  gap: 16px;
  padding: 12px 0;
}

/* Separación entre varias fechas ocupadas */
.pedido-existente + .pedido-existente {
  border-top: 1px solid var(--rechazado);
}

/* Evita que el botón se comprima */
.pedido-existente .boton {
  flex-shrink: 0;
}

/* Advertencias relacionadas con el horario de corte. */
.aviso-corte {
  padding: 12px 16px;
  margin: 12px 0;

  border: 1px solid #dc2626;
  border-left: 4px solid #dc2626;
  border-radius: 8px;

  color: #991b1b;
  background-color: #fee2e2;

  font-size: 14px;
  line-height: 1.5;
}

.aviso-corte strong {
  color: #b91c1c;
  font-weight: 700;
}


.contador-incluidos,
.contador-excluidos {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.contador-incluidos > span {
  color: #16789e;
  font-size: 0.8rem;
}

.contador-excluidos > span {
  color: var(--texto-suave);
  font-size: 0.9rem;
}



/* EXCLUSIÓN DE DÍAS */

.exclusion-dias {
  margin-top: 16px;
}

.contenedor-calendario {
  margin-top: 14px;
  padding: 12px;

  background: var(--superficie-suave);
  border: 1px solid var(--borde);
  border-left: 4px solid #16789e;
  border-radius: 12px;
}

.contenedor-calendario > .texto-suave {
  margin: 0;
  font-size: 0.8rem;
}


/* Contenedor de los meses */
.calendarios {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 16px;
  margin-top: 14px;
}

/* Calendario individual */
.mes-calendario {
  width: 100%;
  max-width: 310px;
  padding: 12px;

  background: var(--superficie);
  border: 1px solid var(--borde);
  border-radius: 10px;
}

.mes-calendario h4 {
  margin: 0 0 10px;

  text-align: center;
  text-transform: capitalize;

  font-size: 0.85rem;
  font-weight: 700;
  color: var(--texto);
}

.dia-semana {
  text-align: center;
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--texto-suave);
}

/* Fechas */

.grilla-calendario {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: 3px;
}

.dia-calendario {
  width: 100%;
  aspect-ratio: 1;

  display: flex;
  align-items: center;
  justify-content: center;

  padding: 0;
  border: 1px solid var(--borde);
  border-radius: 5px;

  background: var(--superficie);
  color: var(--texto);

  font-size: 0.75rem;
  cursor: pointer;

  transition: background 0.15s ease;
}

/* Fecha incluida */

.dia-calendario.dia-incluido {
  background: #16789e;
  color: #fff;
  border-color: #16789e;
  font-weight: 700;
}

/* Fecha excluida */

.dia-calendario.dia-excluido {
  background: var(--superficie-suave);
  color: var(--texto-suave);
  border: 1px dashed var(--borde);

  text-decoration: line-through;
}

/* Fechas fuera del período */

.dia-calendario:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

/* Interacción */

.dia-calendario:not(:disabled):hover {
  filter: brightness(0.9);
}

.dia-calendario:focus-visible {
  outline: 2px solid var(--datos);
  outline-offset: 2px;
}

/* Resumen */

.resumen-fechas {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;

  margin-top: 16px;
  padding-top: 12px;

  border-top: 1px solid var(--borde);

  font-size: 0.85rem;
  font-weight: 600;
  color: var(--texto);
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