<!-- Selector del resumen que se descarga y acción para iniciar su exportación CSV. -->
<script setup>
import IconoLinea from '@/componentes/IconoLinea.vue'

/** Tipo de resumen enlazado con `v-model:tipo-csv` en el componente padre. */
const tipoCsv = defineModel('tipoCsv', { required: true })

/** Estado visual de descarga para deshabilitar la acción mientras se prepara el archivo. */
defineProps({ descargando: { type: Boolean, default: false } })

/** `exportar` solicita al padre descargar el resumen seleccionado con los filtros aplicados. */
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
