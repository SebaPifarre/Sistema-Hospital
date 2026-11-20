<script setup>
import IconoLinea from '@/componentes/IconoLinea.vue'
const tipoCsv = defineModel('tipoCsv', { required: true })
const vistaPreviaVisible = defineModel('vistaPreviaVisible', { required: true })
defineProps({ cargandoCsv: { type: Boolean, default: false }, descargando: { type: Boolean, default: false }, vistaPreviaCsv: { type: String, default: '' } })
defineEmits(['previsualizar', 'exportar'])
</script>
<template>  <section class="tarjeta panel-csv" aria-label="Exportar reporte CSV">
    <div class="cabecera-csv">
      <div>
        <span class="sobrelinea">Datos exportables</span>
        <h2>Vista previa del CSV</h2>
        <p>La exportación requiere un rango de fechas completo.</p>
      </div>
      <div class="acciones-csv">
        <div class="control selector-csv">
          <select id="tipo-csv" v-model="tipoCsv" aria-label="Tipo de reporte para el CSV" @change="vistaPreviaVisible = false">
            <option value="pedidos">Solicitudes</option>
            <option value="autorizaciones">Autorizaciones</option>
            <option value="entregas">Entregas</option>
          </select>
        </div>
        <button type="button" class="boton boton-secundario" :disabled="cargandoCsv" @click="$emit('previsualizar')">
          <IconoLinea nombre="buscar" :tamano="16" />
          {{ cargandoCsv ? 'Cargando…' : vistaPreviaVisible ? 'Ocultar vista previa' : 'Vista previa' }}
        </button>
        <button type="button" class="boton boton-primario" :disabled="descargando" @click="$emit('exportar')">
          <IconoLinea nombre="descargar" :tamano="16" />
          {{ descargando ? 'Preparando CSV…' : 'Descargar CSV' }}
        </button>
      </div>
    </div>
    <pre v-if="vistaPreviaVisible" class="vista-previa-csv">{{ vistaPreviaCsv }}</pre>
  </section>
</template>
