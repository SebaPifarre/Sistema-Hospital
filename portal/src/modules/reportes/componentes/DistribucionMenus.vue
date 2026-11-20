<script setup>
import { ref } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'

defineProps({
  cargando: { type: Boolean, default: false }, distribucionMenus: { type: Array, required: true },
  datosDistribucionMenus: { type: Object, required: true },
})
const vistaTabla = ref(false)
</script>
<template>    <article class="tarjeta tarjeta-grafico grafico-menus">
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
      <div v-else class="grafico-menu-contenedor">
        <svg class="grafico-menu-svg" :viewBox="`0 0 ${datosDistribucionMenus.ancho} ${datosDistribucionMenus.alto}`" role="img" aria-label="Distribución de solicitudes por menú">
          <g v-for="menu in datosDistribucionMenus.filas" :key="menu.id">
            <text x="8" :y="menu.y + 8" class="texto-menu-svg">{{ menu.nombre }}</text>
            <rect x="140" :y="menu.y + 18" width="220" height="11" rx="5.5" class="pista-menu-svg" />
            <rect x="140" :y="menu.y + 18" :width="menu.anchoBarra" height="11" rx="5.5" :class="['barra-menu-svg', `menu-${menu.clase}`]" />
            <text x="374" :y="menu.y + 8" class="valor-menu-svg numeros" text-anchor="end">{{ menu.total.toLocaleString('es-AR') }}</text>
            <title>{{ menu.nombre }}: {{ menu.total }} solicitudes</title>
          </g>
        </svg>
      </div>
      <footer class="pie-grafico">Distribución según los menús disponibles y los filtros aplicados.</footer>
    </article></template>
