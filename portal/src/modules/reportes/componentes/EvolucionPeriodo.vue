<!--
  Presenta la evolución de comidas según el período seleccionado y las series
  agrupadas. Se puede alternar entre gráfico de líneas y tabla de valores.
-->
<script setup>
import { computed, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import GraficoCanvas from './GraficoCanvas.vue'
import { colorSerie, opcionesLinea } from '../graficos'

/** Series, etiquetas temporales y estado de carga preparados por la vista. */
const props = defineProps({
  cargando: { type: Boolean, default: false },
  datos: { type: Object, required: true },
})
const vistaTabla = ref(false)
const revisionTema = ref(0)
const etiquetas = computed(() => props.datos.etiquetas.map((etiqueta) => etiqueta.texto))

/** Adapta cada agrupación a una serie de puntos para el gráfico de líneas. */
const datosChart = computed(() => ({
  datasets: props.datos.series.map((serie, indice) => ({
    label: serie.nombre,
    data: serie.valores.map((punto, indicePeriodo) => ({
      x: serie.valores.length === 1 ? 0.5 : indicePeriodo,
      y: punto.valor,
    })),
    borderColor: colorSerie(indice),
    backgroundColor: colorSerie(indice),
    borderWidth: 2,
    pointRadius: etiquetas.value.length > 180 ? 0 : 2.5,
    pointHoverRadius: 5,
    tension: 0.18,
  })),
}))

/** Configura los ejes y la decimación; la leyenda se muestra debajo del canvas. */
const opcionesChart = computed(() => opcionesLinea(etiquetas.value, revisionTema.value, { mostrarLeyenda: false }))
</script>

<template>
  <article class="tarjeta tarjeta-grafico grafico-tendencia grafico-evolucion-periodo">
    <div class="cabecera-grafico">
      <div>
        <span class="sobrelinea">Evolución</span>
        <h2>Cantidad de comidas en el período</h2>
      </div>
      <button type="button" class="boton boton-fantasma boton-tabla" :aria-pressed="vistaTabla" @click="vistaTabla = !vistaTabla">
        <IconoLinea nombre="tabla" :tamano="16" />
        {{ vistaTabla ? 'Ver gráfico' : 'Ver como tabla' }}
      </button>
    </div>
    <div v-if="cargando" class="estado estado-cargando" aria-busy="true">
      <span class="girando" aria-hidden="true"></span> Actualizando gráfico…
    </div>
    <div v-else-if="datos.series.length === 0 || datos.etiquetas.length === 0" class="estado estado-grafico">
      <h3>No hay resultados para estos filtros</h3>
      <p>Probá con otro período o quitá alguno de los filtros.</p>
    </div>
    <div v-else-if="vistaTabla" class="desplazable tabla-contenedor">
      <table class="tabla-reportes">
        <thead><tr>
          <th scope="col">Período</th>
          <th v-for="serie in datos.series" :key="serie.id" scope="col">{{ serie.nombre }}</th>
        </tr></thead>
        <tbody><tr v-for="(etiqueta, indice) in datos.etiquetas" :key="`${etiqueta.texto}-${indice}`">
          <th scope="row">{{ etiqueta.texto }}</th>
          <td v-for="serie in datos.series" :key="serie.id" class="numeros">{{ (serie.valores[indice]?.valor ?? 0).toLocaleString('es-AR') }}</td>
        </tr></tbody>
      </table>
    </div>
    <div v-else class="grafico-svg-contenedor">
      <GraficoCanvas
        tipo="line"
        :datos="datosChart"
        :opciones="opcionesChart"
        :altura="340"
        etiqueta="Evolución de la cantidad de comidas en el período seleccionado"
        @tema-cambio="revisionTema++"
      />
      <div class="leyenda-grafico" aria-label="Grupos de la evolución">
        <span v-for="(serie, indice) in datos.series" :key="serie.id" class="leyenda-item"><i :style="{ backgroundColor: colorSerie(indice) }"></i> {{ serie.nombre }}</span>
      </div>
    </div>
    <footer class="pie-grafico">Totales agrupados según los filtros aplicados.</footer>
  </article>
</template>

<style scoped>
.grafico-svg-contenedor {
  min-width: 0;
}

.leyenda-grafico {
  display: flex;
  max-height: 100px;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px 14px;
  margin: 8px 0 10px;
  overflow-y: auto;
}

.leyenda-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--texto-suave);
  font-size: .76rem;
}

.leyenda-item i {
  width: 11px;
  height: 11px;
  flex: none;
  border-radius: 3px;
}
</style>
