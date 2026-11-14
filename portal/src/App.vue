<script setup>
import { RouterView } from 'vue-router'
import AvisosFlotantes from '@/componentes/AvisosFlotantes.vue'
</script>

<template>
  <RouterView />
  <!-- avisos flotantes (errores de la API y avisos de las vistas): en todas las pantallas -->
  <AvisosFlotantes />
</template>
