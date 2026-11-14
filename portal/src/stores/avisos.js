/**
 * Avisos flotantes (toasts) del portal.
 *
 * Los errores de la API los agrega solo el cliente HTTP (api/cliente.js); las vistas
 * no tienen que hacer nada para mostrarlos. Las vistas pueden usar avisar() para
 * otros avisos, por ejemplo uno de éxito después de una acción.
 *
 * Los dibuja el componente AvisosFlotantes, que está en App.vue.
 */
import { defineStore } from 'pinia'

const DURACION_MS = 6000

// por id de aviso: el temporizador de cierre automático (avisos comunes) o las funciones que
// esperan la decisión del usuario (avisos con "Reintentar"). No van en el estado: no se muestran
const asociados = new Map()

let ultimoId = 0

export const useAvisosStore = defineStore('avisos', {
  state: () => ({
    /**
     * Avisos visibles, del más viejo al más nuevo.
     * Cada uno: { id, mensaje, tipo: 'error' | 'exito' | 'info', reintentable, veces }.
     */
    lista: [],
  }),

  actions: {
    /**
     * Muestra un aviso que se cierra solo a los 6 segundos (o antes, si el usuario lo cierra).
     *
     * Si ya hay un aviso visible con el mismo mensaje y tipo, no agrega otro: lo
     * vuelve a mostrar los 6 segundos completos.
     *
     * @example
     * import { useAvisosStore } from '@/stores/avisos'
     * useAvisosStore().avisar('Enviaste 5 pedidos', 'exito')
     *
     * @param {string} mensaje - texto del aviso.
     * @param {'error'|'exito'|'info'} [tipo='info'] - define el color.
     */
    avisar(mensaje, tipo = 'info') {
      let aviso = this.lista.find((a) => !a.reintentable && a.mensaje === mensaje && a.tipo === tipo)
      if (aviso) {
        aviso.veces++
      } else {
        aviso = { id: ++ultimoId, mensaje, tipo, reintentable: false, veces: 1 }
        this.lista.push(aviso)
      }
      clearTimeout(asociados.get(aviso.id))
      asociados.set(aviso.id, setTimeout(() => this.cerrar(aviso.id), DURACION_MS))
    },

    /**
     * Muestra un aviso de error con el botón "Reintentar" y espera la decisión del usuario.
     *
     * No se cierra solo. Si varios requests fallan con el mismo mensaje, comparten un
     * solo aviso: la decisión del usuario vale para todos.
     *
     * @param {string} mensaje - texto del aviso.
     * @returns {Promise<boolean>} true si el usuario eligió reintentar, false si cerró el aviso.
     */
    avisarConReintento(mensaje) {
      return new Promise((resolver) => {
        let aviso = this.lista.find((a) => a.reintentable && a.mensaje === mensaje)
        if (aviso) {
          aviso.veces++
        } else {
          aviso = { id: ++ultimoId, mensaje, tipo: 'error', reintentable: true, veces: 1 }
          this.lista.push(aviso)
        }
        const pendientes = asociados.get(aviso.id) ?? []
        asociados.set(aviso.id, [...pendientes, resolver])
      })
    },

    /**
     * Cierra un aviso. Si tenía "Reintentar", los requests que esperaban reciben su error.
     *
     * @param {number} id - id del aviso.
     */
    cerrar(id) {
      this.quitar(id, false)
    },

    /**
     * Cierra un aviso con "Reintentar" y repite los requests que esperaban.
     *
     * @param {number} id - id del aviso.
     */
    reintentar(id) {
      this.quitar(id, true)
    },

    /**
     * Saca un aviso de la lista y libera lo que tenía asociado.
     *
     * @param {number} id - id del aviso.
     * @param {boolean} reintentar - la decisión que reciben los requests en espera.
     */
    quitar(id, reintentar) {
      const aviso = this.lista.find((a) => a.id === id)
      if (!aviso) return
      const asociado = asociados.get(id)
      if (aviso.reintentable) asociado?.forEach((resolver) => resolver(reintentar))
      else clearTimeout(asociado)
      asociados.delete(id)
      this.lista = this.lista.filter((a) => a.id !== id)
    },
  },
})
