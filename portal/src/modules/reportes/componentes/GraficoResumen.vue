<!--
  Compara solicitudes pedidas, autorizadas y entregadas por agrupación.
  Incluye tabla alternativa, estados de carga/error y acción de reintento.
-->
<script setup>
import { computed, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import GraficoCanvas from './GraficoCanvas.vue'
import { colorTema, opcionesLinea } from '../graficos'

/** Filas y etiquetas del resumen, filtros activos y acciones de estado de la vista. */
const props = defineProps({
  filasGrafico: { type: Array, required: true },
  datosGrafico: { type: Object, required: true },
  filtros: { type: Object, required: true },
  agrupaciones: { type: Array, required: true },
  cantidadGrupos: { type: Number, required: true },
  cargando: { type: Boolean, default: false },
  errorCarga: { type: Boolean, default: false },
  nombreAgrupacion: { type: Function, required: true },
})
defineEmits(['reintentar'])

const vistaTabla = ref(false)
const revisionTema = ref(0)
const etiquetas = computed(() => props.datosGrafico.etiquetas.map((etiqueta) => etiqueta.texto))

/** Prepara las tres series de cantidades en el formato lineal de Chart.js. */
const datosChart = computed(() => {
  void revisionTema.value
  return {
    datasets: props.datosGrafico.series.map((serie) => {
    const color = serie.id === 'pedidas'
      ? colorTema('--graf-pedidas', '#b8d6e3')
      : serie.id === 'autorizadas'
        ? colorTema('--graf-autorizadas', '#3e9bc0')
        : colorTema('--graf-entregadas', '#0d2a47')
    return {
      label: serie.nombre,
      data: serie.valores.map((punto, indice) => ({
        x: serie.valores.length === 1 ? 0.5 : indice,
        y: punto.valor,
      })),
      borderColor: color,
      backgroundColor: color,
      borderWidth: 2.5,
      pointRadius: etiquetas.value.length > 180 ? 0 : 3,
      pointHoverRadius: 5,
      tension: 0.18,
    }
    }),
  }
})

/** Aplica escala, tooltip, leyenda y decimación para períodos con muchos puntos. */
const opcionesChart = computed(() => opcionesLinea(etiquetas.value, revisionTema.value))
</script>

<template>
  <article class="tarjeta tarjeta-grafico grafico-tendencia">
    <div class="cabecera-grafico">
      <div>
        <span class="sobrelinea">Evolución</span>
        <h2>Pedidos, autorizaciones y entregas</h2>
      </div>
      <button type="button" class="boton boton-fantasma boton-tabla" :aria-pressed="vistaTabla" @click="vistaTabla = !vistaTabla">
        <IconoLinea nombre="tabla" :tamano="16" />
        {{ vistaTabla ? 'Ver gráfico' : 'Ver como tabla' }}
      </button>
    </div>

    <div v-if="cargando" class="estado estado-cargando" aria-busy="true">
      <span class="girando" aria-hidden="true"></span> Actualizando gráficos…
    </div>
    <div v-else-if="errorCarga" class="estado estado-grafico">
      <h3>No se pudieron cargar los reportes</h3>
      <p>Revisá la conexión e intentá de nuevo.</p>
      <button type="button" class="boton boton-secundario" @click="$emit('reintentar')">Reintentar</button>
    </div>
    <div v-else-if="filasGrafico.length === 0" class="estado estado-grafico">
      <h3>No hay resultados para estos filtros</h3>
      <p>Probá con otro período o quitá alguno de los filtros.</p>
    </div>
    <div v-else-if="vistaTabla" class="desplazable tabla-contenedor">
      <table class="tabla-reportes">
        <thead><tr>
          <th scope="col">Agrupación</th><th scope="col">Pedidas</th><th scope="col">Autorizadas</th>
          <th scope="col">Entregadas</th><th scope="col">Autorizadas sin entregar</th>
          <th scope="col">Regulares</th><th scope="col">Excepciones</th><th scope="col">Residentes</th><th scope="col">Sin autorizar</th>
        </tr></thead>
        <tbody><tr v-for="fila in filasGrafico" :key="fila.agrupacion">
          <th scope="row">{{ nombreAgrupacion(fila.agrupacion) }}</th>
          <td class="numeros">{{ fila.pedidas.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.autorizadas.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.entregadas.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.autorizadas_sin_entregar.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.regulares.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.excepciones.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.residentes.toLocaleString('es-AR') }}</td>
          <td class="numeros">{{ fila.diferencia.toLocaleString('es-AR') }}</td>
        </tr></tbody>
      </table>
    </div>
    <div v-else class="grafico-svg-contenedor">
      <GraficoCanvas
        tipo="line"
        :datos="datosChart"
        :opciones="opcionesChart"
        :altura="280"
        etiqueta="Evolución de pedidos, autorizaciones y entregas"
        @tema-cambio="revisionTema++"
      />
    </div>
    <footer class="pie-grafico">
      <span>{{ cantidadGrupos }} {{ cantidadGrupos === 1 ? 'grupo' : 'grupos' }} · por {{ agrupaciones.find((item) => item.id === filtros.agrupar_por)?.nombre.toLowerCase() }}</span>
      <span v-if="filtros.fecha_desde && filtros.fecha_hasta">{{ filtros.fecha_desde }} — {{ filtros.fecha_hasta }}</span>
      <span v-else>Todo el período disponible</span>
    </footer>
  </article>
</template>
