import { defineStore } from 'pinia'
import cliente from '@/api/cliente'

let cargaEnCurso = null

export const useConfiguracionStore = defineStore('configuracion', {
  state: () => ({
    valores: null,
    cargando: false,
    cargada: false,
  }),

  actions: {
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
