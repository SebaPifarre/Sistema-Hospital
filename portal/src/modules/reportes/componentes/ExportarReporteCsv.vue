<script setup>
import IconoLinea from '@/componentes/IconoLinea.vue'
const tipoCsv = defineModel('tipoCsv', { required: true })
defineProps({ descargando: { type: Boolean, default: false } })
defineEmits(['exportar'])
</script>
<template>  <section class="tarjeta panel-csv" aria-label="Exportar reporte CSV">
    <div class="cabecera-csv">
      <div>
        <span class="sobrelinea">Datos exportables</span>
        <h2>Exportar reporte CSV</h2>
        <p>La exportación requiere un rango de fechas completo.</p>
      </div>
      <div class="acciones-csv">
        <div class="control selector-csv">
          <select id="tipo-csv" v-model="tipoCsv" aria-label="Tipo de reporte para el CSV">
            <option value="pedidos">Solicitudes</option>
            <option value="autorizaciones">Autorizaciones</option>
            <option value="entregas">Entregas</option>
          </select>
        </div>
        <button type="button" class="boton boton-primario" :disabled="descargando" @click="$emit('exportar')">
          <IconoLinea nombre="descargar" :tamano="16" />
          {{ descargando ? 'Preparando CSV…' : 'Descargar CSV' }}
        </button>
      </div>
    </div>
  </section>
</template>
