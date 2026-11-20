<!--
  Muestra las comidas agrupadas por sector. Ofrece una vista de barras y otra
  tabular para consultar los mismos resultados.
-->
<script setup>
import { computed, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import GraficoCanvas from './GraficoCanvas.vue'
import { colorTema, opcionesBarras } from '../graficos'

/** Filas agrupadas por sector y estado de carga de la consulta. */
const props = defineProps({
  cargando: { type: Boolean, default: false },
  distribucionSectores: { type: Array, required: true },
  datosDistribucionSectores: { type: Object, required: true },
})
const vistaTabla = ref(false)
const revisionTema = ref(0)
const etiquetas = computed(() => props.distribucionSectores.map((sector) => sector.agrupacion))

/** Convierte las filas del resumen en etiquetas y valores para las barras de Chart.js. */
const datosGrafico = computed(() => {
  void revisionTema.value
  return {
    labels: etiquetas.value,
    datasets: [{
    label: 'Comidas',
    data: props.datosDistribucionSectores.filas.map((sector) => sector.total),
    backgroundColor: colorTema('--datos', '#16789e'),
    borderRadius: 6,
    barThickness: 12,
    }],
  }
})

/** Mantiene los ejes, tooltips y colores legibles con el tema seleccionado. */
const opcionesGrafico = computed(() => opcionesBarras(etiquetas.value, revisionTema.value))

/** Ajusta la altura al número de sectores dentro de un área con desplazamiento. */
const alturaGrafico = computed(() => Math.max(220, props.distribucionSectores.length * 48 + 36))
</script>

<template>
  <article class="tarjeta tarjeta-grafico grafico-menus">
    <div class="cabecera-grafico">
      <div>
        <span class="sobrelinea">Distribución</span>
        <h2>Comidas por sector</h2>
      </div>
      <button type="button" class="boton boton-fantasma boton-tabla" :aria-pressed="vistaTabla" @click="vistaTabla = !vistaTabla">
        <IconoLinea nombre="tabla" :tamano="16" />
        {{ vistaTabla ? 'Ver gráfico' : 'Ver como tabla' }}
      </button>
      <span class="conteo-resultados">{{ distribucionSectores.length }} sectores</span>
    </div>
    <div v-if="cargando" class="estado-cargando estado-menus"><span class="girando" aria-hidden="true"></span> Cargando…</div>
    <div v-else-if="distribucionSectores.length === 0" class="estado estado-menus">
      <p>No hay comidas por sector para mostrar.</p>
    </div>
    <div v-else-if="vistaTabla" class="desplazable tabla-contenedor">
      <table class="tabla-reportes">
        <thead><tr><th scope="col">Sector</th><th scope="col">Comidas</th></tr></thead>
        <tbody><tr v-for="sector in datosDistribucionSectores.filas" :key="sector.agrupacion">
          <th scope="row">{{ sector.agrupacion }}</th>
          <td class="numeros">{{ sector.total.toLocaleString('es-AR') }}</td>
        </tr></tbody>
      </table>
    </div>
    <div v-else class="grafico-menu-contenedor grafico-barras-desplazable">
      <GraficoCanvas
        tipo="bar"
        :datos="datosGrafico"
        :opciones="opcionesGrafico"
        :altura="alturaGrafico"
        etiqueta="Distribución de comidas por sector"
        @tema-cambio="revisionTema++"
      />
    </div>
    <footer class="pie-grafico">Total de comidas agrupadas por sector y período seleccionado.</footer>
  </article>
</template>

<style scoped>
.grafico-barras-desplazable {
  max-height: 480px;
  overflow-y: auto;
}
</style>
