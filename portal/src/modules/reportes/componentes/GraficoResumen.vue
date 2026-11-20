<script setup>
import { ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
defineProps({
  filasGrafico: { type: Array, required: true }, datosGrafico: { type: Object, required: true },
  filtros: { type: Object, required: true }, agrupaciones: { type: Array, required: true },
  cantidadGrupos: { type: Number, required: true }, cargando: { type: Boolean, default: false },
  errorCarga: { type: Boolean, default: false }, nombreAgrupacion: { type: Function, required: true },
})
defineEmits(['reintentar'])
const vistaTabla = ref(false)
</script>
<template>    <article class="tarjeta tarjeta-grafico grafico-tendencia">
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
        <svg class="grafico-svg" :viewBox="`0 0 ${datosGrafico.ancho} ${datosGrafico.alto}`" role="img" aria-label="Evolución de pedidos, autorizaciones y entregas">
          <g v-for="(guia, indice) in datosGrafico.guias" :key="indice">
            <line :x1="datosGrafico.izquierda" :x2="datosGrafico.ancho - 18" :y1="guia.y" :y2="guia.y" class="linea-guia" />
            <text :x="datosGrafico.izquierda - 10" :y="guia.y + 4" class="texto-eje" text-anchor="end">{{ guia.valor }}</text>
          </g>
          <line :x1="datosGrafico.izquierda" :x2="datosGrafico.ancho - 18" :y1="datosGrafico.alto - 42" :y2="datosGrafico.alto - 42" class="linea-eje" />
          <g v-for="(etiqueta, indice) in datosGrafico.etiquetas" :key="indice">
            <text v-if="etiqueta.mostrar" :x="etiqueta.x" :y="datosGrafico.alto - 14" class="texto-eje etiqueta-eje" text-anchor="middle">{{ etiqueta.texto }}</text>
          </g>
          <g v-for="serie in datosGrafico.series" :key="serie.id">
            <polyline :points="serie.puntos" :class="['linea-serie', serie.clase]" pathLength="1" />
            <circle v-for="punto in serie.valores" :key="`${serie.id}-${punto.agrupacion}`" :cx="punto.x" :cy="punto.y" r="4.5" :class="['punto-serie', serie.clase]">
              <title>{{ serie.nombre }} · {{ punto.agrupacion }}: {{ punto.valor }}</title>
            </circle>
          </g>
        </svg>
        <div class="leyenda-grafico" aria-label="Series del gráfico">
          <span class="leyenda-item"><i class="leyenda-pedidas"></i> Pedidas</span>
          <span class="leyenda-item"><i class="leyenda-autorizadas"></i> Autorizadas</span>
          <span class="leyenda-item"><i class="leyenda-entregadas"></i> Entregadas</span>
        </div>
      </div>
      <footer class="pie-grafico">
        <span>{{ cantidadGrupos }} {{ cantidadGrupos === 1 ? 'grupo' : 'grupos' }} · por {{ agrupaciones.find((item) => item.id === filtros.agrupar_por)?.nombre.toLowerCase() }}</span>
        <span v-if="filtros.fecha_desde && filtros.fecha_hasta">{{ filtros.fecha_desde }} — {{ filtros.fecha_hasta }}</span>
        <span v-else>Todo el período disponible</span>
      </footer>
    </article></template>
