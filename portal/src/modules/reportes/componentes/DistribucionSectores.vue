<script setup>
defineProps({
  cargando: { type: Boolean, default: false },
  distribucionSectores: { type: Array, required: true },
  datosDistribucionSectores: { type: Object, required: true },
})
</script>

<template>
  <article class="tarjeta tarjeta-grafico grafico-menus">
    <div class="cabecera-grafico">
      <div>
        <span class="sobrelinea">Distribución</span>
        <h2>Comidas por sector</h2>
      </div>
      <span class="conteo-resultados">{{ distribucionSectores.length }} sectores</span>
    </div>
    <div v-if="cargando" class="estado-cargando estado-menus"><span class="girando" aria-hidden="true"></span> Cargando…</div>
    <div v-else-if="distribucionSectores.length === 0" class="estado estado-menus">
      <p>No hay comidas por sector para mostrar.</p>
    </div>
    <div v-else class="grafico-menu-contenedor">
      <svg class="grafico-menu-svg" :viewBox="`0 0 ${datosDistribucionSectores.ancho} ${datosDistribucionSectores.alto}`" role="img" aria-label="Distribución de comidas por sector">
        <g v-for="sector in datosDistribucionSectores.filas" :key="sector.agrupacion">
          <text x="8" :y="sector.y + 8" class="texto-menu-svg">{{ sector.agrupacion }}</text>
          <rect x="140" :y="sector.y + 18" width="220" height="11" rx="5.5" class="pista-menu-svg" />
          <rect x="140" :y="sector.y + 18" :width="sector.anchoBarra" height="11" rx="5.5" class="barra-menu-svg menu-general" />
          <text x="374" :y="sector.y + 8" class="valor-menu-svg numeros" text-anchor="end">{{ sector.total.toLocaleString('es-AR') }}</text>
          <title>{{ sector.agrupacion }}: {{ sector.total }} comidas</title>
        </g>
      </svg>
    </div>
    <footer class="pie-grafico">Total de comidas agrupadas por sector y período seleccionado.</footer>
  </article>
</template>
