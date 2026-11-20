import { defineStore } from 'pinia'
import cliente from '@/api/cliente'

// Comparte una única solicitud entre llamadas simultáneas a cargar().
let cargaEnCurso = null

/**
 * Configuración general del portal.
 *
 * Conserva en memoria los valores obtenidos de GET /configuracion/. El primer
 * componente que necesite la configuración puede llamar a cargar(); las llamadas
 * posteriores reutilizan los datos ya cargados, salvo que pidan actualizarlos.
 *
 * @example
 * import { useConfiguracionStore } from '@/stores/configuracion'
 * const configuracion = useConfiguracionStore()
 * await configuracion.cargar()
 * console.log(configuracion.valores)
 */
export const useConfiguracionStore = defineStore('configuracion', {
  state: () => ({
    /** Valores devueltos por la API, o null hasta que termina la primera carga. */
    valores: null,
    /** Indica si hay una solicitud de configuración en curso. */
    cargando: false,
    /** Indica si ya se obtuvo correctamente la configuración al menos una vez. */
    cargada: false,
  }),

  actions: {
    /**
     * Obtiene la configuración del portal y la guarda en el estado del store.
     *
     * Si la configuración ya está cargada, no vuelve a pedirla salvo que se pase
     * `actualizar: true`. Si hay una solicitud en curso, devuelve esa misma promesa
     * para que las llamadas simultáneas compartan la petición. Una actualización
     * solicitada mientras ya hay una petición en curso también comparte esa petición.
     *
     * El request usa `sinAviso` porque el cliente HTTP no debe mostrar un aviso
     * flotante por este error; el componente que necesite la configuración puede
     * manejar el rechazo de la promesa.
     *
     * @param {object} [opciones] opciones de carga.
     * @param {boolean} [opciones.actualizar=false] vuelve a consultar aunque ya se
     *   haya cargado la configuración.
     * @returns {Promise<void>} se resuelve cuando los valores quedan guardados.
     * @throws El error del cliente HTTP si la API no puede devolver la configuración.
     *
     * @example
     * await useConfiguracionStore().cargar()
     * await useConfiguracionStore().cargar({ actualizar: true })
     */
    async cargar({ actualizar = false } = {}) {
      if (this.cargada && !actualizar) return
      if (cargaEnCurso) return cargaEnCurso

      this.cargando = true
      cargaEnCurso = cliente
        .get('/configuracion/', { sinAviso: true })
        .then(({ data }) => {
          this.valores = data
          this.cargada = true
        })
        .finally(() => {
          this.cargando = false
          cargaEnCurso = null
        })

      return cargaEnCurso
    },
  },
})
