<script setup>
import { ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'

defineProps({
  cargando: { type: Boolean, default: false },
  datos: { type: Object, required: true },
})
const vistaTabla = ref(false)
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
      <svg class="grafico-svg" :viewBox="`0 0 ${datos.ancho} ${datos.alto}`" role="img" aria-label="Evolución de la cantidad de comidas en el período seleccionado">
        <g v-for="(guia, indice) in datos.guias" :key="indice">
          <line :x1="datos.izquierda" :x2="datos.ancho - 18" :y1="guia.y" :y2="guia.y" class="linea-guia" />
          <text :x="datos.izquierda - 10" :y="guia.y + 4" class="texto-eje" text-anchor="end">{{ guia.valor }}</text>
        </g>
        <line :x1="datos.izquierda" :x2="datos.ancho - 18" :y1="datos.alto - 42" :y2="datos.alto - 42" class="linea-eje" />
        <g v-for="(etiqueta, indice) in datos.etiquetas" :key="indice">
          <text v-if="etiqueta.mostrar" :x="etiqueta.x" :y="datos.alto - 14" class="texto-eje etiqueta-eje" text-anchor="middle">{{ etiqueta.texto }}</text>
        </g>
        <g v-for="serie in datos.series" :key="serie.id">
          <polyline :points="serie.puntos" class="linea-serie" :style="{ stroke: serie.color }" pathLength="1" />
          <circle v-for="punto in serie.valores" :key="`${serie.id}-${punto.agrupacion}`" :cx="punto.x" :cy="punto.y" r="4.5" class="punto-serie" :style="{ fill: serie.color }">
            <title>{{ serie.nombre }} · {{ punto.agrupacion }}: {{ punto.valor }} comidas</title>
          </circle>
        </g>
      </svg>
      <div class="leyenda-grafico" aria-label="Grupos de la evolución">
        <span v-for="serie in datos.series" :key="serie.id" class="leyenda-item"><i :style="{ backgroundColor: serie.color }"></i> {{ serie.nombre }}</span>
      </div>
    </div>
    <footer class="pie-grafico">Totales agrupados según los filtros aplicados.</footer>
  </article>
</template>
