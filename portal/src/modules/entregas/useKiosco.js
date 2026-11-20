/**
 * Estado compartido del kiosco: el reloj, la comida en curso (o la elegida a mano), los
 * catálogos que usa y si hay conexión con la API.
 *
 * Lo comparten el layout (barra, turno) y la pantalla de entrega. El retiro en curso
 * (las personas elegidas) no está acá: es de la pantalla y se descarta al salir.
 */
import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { listarSectores, listarTiposComida } from '@/api/catalogos'
import { obtenerConfiguracionEntregas } from './servicio'
import { MAX_PERSONAS } from './validaciones'
import { obtenerComidas } from '@/utils/comidas'
import { useConfiguracionStore } from '@/stores/configuracion'
import { normalizarTexto } from '@/utils/formatos'
import { comidaEnCurso } from './comidaEnCurso'

const MS_RELOJ = 15_000

export const useKioscoStore = defineStore('kiosco', () => {
  const ahora = ref(new Date())
  const comidaManual = ref(null) // id de la comida elegida a mano, o null (la automática)
  const tipos = ref([]) // tipos de comida de la API: [{ id, nombre }]
  const sectores = ref([]) // sectores de la API: [{ id, nombre, ... }]
  const enLinea = ref(true)
  const turnoAbierto = ref(false)
  const maxPersonas = ref(MAX_PERSONAS) // tope de personas por entrega; se actualiza con el del servidor
  let reloj = null

  const configuracion = useConfiguracionStore()

  // las cuatro comidas con los horarios que configuró el Servicio de Alimentación (GET /configuracion/);
  // si todavía no llegaron, los de utils/comidas
  const horarios = computed(() => obtenerComidas(configuracion))
  const enCurso = computed(() => comidaEnCurso(ahora.value, horarios.value))
  const comidaId = computed(() => comidaManual.value ?? enCurso.value)
  const esManual = computed(
    () => comidaManual.value !== null && comidaManual.value !== enCurso.value,
  )

  // las comidas + el id que tiene cada una en la API (se relacionan por el nombre)
  const comidas = computed(() =>
    horarios.value.map((comida) => ({
      ...comida,
      idApi:
        tipos.value.find((t) => normalizarTexto(t.nombre) === normalizarTexto(comida.nombre))?.id ??
        null,
    })),
  )
  const comida = computed(() => comidas.value.find((c) => c.id === comidaId.value))

  /**
   * Nombre de un sector a partir de su id.
   *
   * @param {number|null} id - id del sector.
   * @returns {string|null} el nombre, o null si no se conoce.
   */
  function nombreDeSector(id) {
    return sectores.value.find((s) => s.id === id)?.nombre ?? null
  }

  /** Elige la comida a mano; elegir la que ya corresponde a la hora vuelve a la automática. */
  function elegirComida(id) {
    comidaManual.value = id === enCurso.value ? null : id
  }

  function volverALaAutomatica() {
    comidaManual.value = null
  }

  /** Pide al servidor cuántas personas entran en una entrega. Si falla, queda el valor por defecto. */
  async function cargarConfiguracion() {
    try {
      maxPersonas.value = (await obtenerConfiguracionEntregas()).max_personas
    } catch {
      // se usa MAX_PERSONAS; igual el servidor rechaza una entrega que se pase del tope
    }
  }

  async function cargarCatalogos() {
    cargarConfiguracion()
    configuracion.cargar().catch(() => {
      // se usan los horarios por defecto; el aviso de mantenimiento lo maneja el cliente HTTP
    })
    try {
      const [tiposApi, sectoresApi] = await Promise.all([listarTiposComida(), listarSectores()])
      tipos.value = tiposApi
      sectores.value = sectoresApi
    } catch {
      // el cliente HTTP ya mostró el aviso; sin los tipos de comida no se puede entregar
    }
  }

  /** Arranca el reloj y carga los catálogos. Se llama al montar el layout. */
  function iniciar() {
    ahora.value = new Date()
    reloj = setInterval(() => (ahora.value = new Date()), MS_RELOJ)
    cargarCatalogos()
  }

  /** Detiene el reloj. Se llama al desmontar el layout. */
  function detener() {
    clearInterval(reloj)
    reloj = null
  }

  return {
    ahora,
    comidaManual,
    tipos,
    sectores,
    enLinea,
    turnoAbierto,
    maxPersonas,
    enCurso,
    comidaId,
    esManual,
    comidas,
    comida,
    nombreDeSector,
    elegirComida,
    volverALaAutomatica,
    cargarCatalogos,
    iniciar,
    detener,
  }
})
