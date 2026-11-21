<!--
  Muestra las solicitudes distribuidas por menú. Permite alternar entre barras
  horizontales y una tabla, y conserva los estados de carga y sin resultados.
-->
<script setup>
import { computed, ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import GraficoCanvas from './GraficoCanvas.vue'
import { colorTema, opcionesBarras } from '../graficos'

/** Menús, totales calculados por la vista y estado de carga de la consulta. */
const props = defineProps({
  cargando: { type: Boolean, default: false },
  distribucionMenus: { type: Array, required: true },
  datosDistribucionMenus: { type: Object, required: true },
})
const vistaTabla = ref(false)
const revisionTema = ref(0)
const etiquetas = computed(() => props.distribucionMenus.map((menu) => menu.nombre))

/** Adapta cada total de menú al formato de datos de Chart.js y asigna el color del tipo de menú. */
const datosGrafico = computed(() => {
  void revisionTema.value
  return {
    labels: etiquetas.value,
    datasets: [{
    label: 'Solicitudes',
    data: props.datosDistribucionMenus.filas.map((menu) => menu.total),
    backgroundColor: props.datosDistribucionMenus.filas.map((menu) => {
      if (menu.clase === 'vegetariano') return colorTema('--vegetariano', '#3a8a3a')
      if (menu.clase === 'celiaco') return colorTema('--celiaco', '#8a3da2')
      return colorTema('--texto-tenue', '#7d91a2')
    }),
    borderRadius: 6,
    barThickness: 12,
    }],
  }
})

/** Configura el eje horizontal, los tooltips y los colores del tema activo. */
const opcionesGrafico = computed(() => opcionesBarras(etiquetas.value, revisionTema.value, 'solicitudes'))

/** Da espacio a cada barra y limita la altura visible para mantener desplazable la lista. */
const alturaGrafico = computed(() => Math.max(220, props.distribucionMenus.length * 48 + 36))
</script>

<template>
  <article class="tarjeta tarjeta-grafico grafico-menus">
    <div class="cabecera-grafico">
      <button type="button" class="boton boton-fantasma boton-tabla" :aria-pressed="vistaTabla" @click="vistaTabla = !vistaTabla">
        <IconoLinea nombre="tabla" :tamano="16" />
        {{ vistaTabla ? 'Ver gráfico' : 'Ver como tabla' }}
      </button>
      <div>
        <span class="sobrelinea">Distribución</span>
        <h2>Solicitudes por menú</h2>
      </div>
      <span class="conteo-resultados">{{ distribucionMenus.length }} menús</span>
    </div>
    <div v-if="cargando" class="estado-cargando estado-menus"><span class="girando" aria-hidden="true"></span> Cargando…</div>
    <div v-else-if="distribucionMenus.length === 0" class="estado estado-menus">
      <p>No hay datos de menús para mostrar.</p>
    </div>
    <div v-else-if="vistaTabla" class="desplazable tabla-contenedor">
      <table class="tabla-reportes">
        <thead><tr><th scope="col">Menú</th><th scope="col">Solicitudes</th></tr></thead>
        <tbody><tr v-for="menu in datosDistribucionMenus.filas" :key="menu.id">
          <th scope="row">{{ menu.nombre }}</th>
          <td class="numeros">{{ menu.total.toLocaleString('es-AR') }}</td>
        </tr></tbody>
      </table>
    </div>
    <div v-else class="grafico-menu-contenedor grafico-barras-desplazable">
      <GraficoCanvas
        tipo="bar"
        :datos="datosGrafico"
        :opciones="opcionesGrafico"
        :altura="alturaGrafico"
        etiqueta="Distribución de solicitudes por menú"
        @tema-cambio="revisionTema++"
      />
    </div>
    <footer class="pie-grafico">Distribución según los menús disponibles y los filtros aplicados.</footer>
  </article>
</template>

<style scoped>
.grafico-barras-desplazable {
  max-height: 480px;
  overflow-y: auto;
}
</style>
