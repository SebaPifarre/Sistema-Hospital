<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import Chart from 'chart.js/auto'
import { colorTema } from '../graficos'

const props = defineProps({
  tipo: { type: String, required: true },
  datos: { type: Object, required: true },
  opciones: { type: Object, required: true },
  altura: { type: Number, default: 320 },
  etiqueta: { type: String, required: true },
})
const emit = defineEmits(['tema-cambio'])

const canvas = ref(null)
let grafico = null
let observadorTema = null

const pluginEtiquetasBarras = {
  id: 'etiquetasBarrasReporte',
  afterDatasetsDraw(chart) {
    if (chart.config.type !== 'bar' || chart.options.indexAxis !== 'y') return

    const contexto = chart.ctx
    contexto.save()
    contexto.fillStyle = colorTema('--texto', '#0d2a47')
    contexto.font = '600 11px system-ui, sans-serif'
    contexto.textAlign = 'left'
    contexto.textBaseline = 'middle'

    chart.data.datasets.forEach((dataset, indiceDataset) => {
      const barras = chart.getDatasetMeta(indiceDataset).data
      barras.forEach((barra, indice) => {
        const valor = Number(dataset.data[indice] ?? 0)
        const { x, y } = barra.getProps(['x', 'y'], true)
        contexto.fillText(valor.toLocaleString('es-AR'), x + 7, y)
      })
    })

    contexto.restore()
  },
}

function clonarConfiguracion(valor) {
  if (Array.isArray(valor)) return valor.map(clonarConfiguracion)
  if (valor && typeof valor === 'object') {
    return Object.fromEntries(
      Object.entries(valor).map(([clave, contenido]) => [clave, clonarConfiguracion(contenido)]),
    )
  }
  return valor
}

function actualizarGrafico() {
  if (!canvas.value) return

  const datos = clonarConfiguracion(props.datos)
  const opciones = clonarConfiguracion(props.opciones)

  if (!grafico || grafico.config.type !== props.tipo) {
    grafico?.destroy()
    grafico = new Chart(canvas.value, {
      type: props.tipo,
      data: datos,
      options: opciones,
      plugins: [pluginEtiquetasBarras],
    })
    return
  }

  grafico.data = datos
  grafico.options = opciones
  grafico.update('none')
}

watch(() => [props.tipo, props.datos, props.opciones], actualizarGrafico, { deep: true })

onMounted(() => {
  actualizarGrafico()
  observadorTema = new MutationObserver(() => emit('tema-cambio'))
  observadorTema.observe(document.documentElement, { attributes: true, attributeFilter: ['data-tema'] })
})

onBeforeUnmount(() => {
  observadorTema?.disconnect()
  grafico?.destroy()
})
</script>

<template>
  <div class="grafico-canvas" :style="{ height: `${altura}px` }">
    <canvas ref="canvas" role="img" :aria-label="etiqueta"></canvas>
  </div>
</template>

<style scoped>
.grafico-canvas {
  position: relative;
  width: 100%;
  min-width: 0;
}

canvas {
  display: block;
}
</style>
