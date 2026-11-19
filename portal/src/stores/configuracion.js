import { defineStore } from 'pinia'
import cliente from '@/api/cliente'

export const useConfiguracionStore = defineStore('configuracion', {
  state: () => ({
    valores: null,
    cargando: false,
    cargada: false,
  }),

  actions: {
    async cargar({ actualizar = false } = {}) {
      if (this.cargando) return
      if (this.cargada && !actualizar) return

      this.cargando = true
      try {
        const { data } = await cliente.get('/configuracion/')
        this.valores = data
        this.cargada = true
      } finally {
        this.cargando = false
      }
    },
  },
})
