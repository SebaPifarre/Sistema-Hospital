<!--
  Panel para editar los filtros del reporte. Actualiza el objeto compartido
  `filtros` y emite eventos para aplicar los valores o limpiar el error visible.
-->
<script setup>
import IconoLinea from '@/componentes/IconoLinea.vue'

/** Filtros editables, catálogos y estado de validación/carga recibidos desde la vista. */
defineProps({
  filtros: { type: Object, required: true },
  opciones: { type: Object, required: true },
  agrupaciones: { type: Array, required: true },
  condiciones: { type: Array, required: true },
  cargandoOpciones: { type: Boolean, default: false },
  cargando: { type: Boolean, default: false },
  error: { type: String, default: '' },
})
/** `aplicar` envía el formulario; `limpiar-error` solicita ocultar el error al corregir fechas. */
defineEmits(['aplicar', 'limpiar-error'])
</script>
<template>  <section class="tarjeta panel-filtros" aria-label="Filtros del reporte">
    <div class="panel-titulo">
      <div>
        <h2>Período y filtros</h2>
        <p>Elegí el intervalo y los criterios para actualizar los indicadores.</p>
      </div>
      <span class="etiqueta-filtros"><IconoLinea nombre="ajustes" :tamano="16" /> Filtros</span>
    </div>

    <form class="formulario-filtros" @submit.prevent="$emit('aplicar')">
      <div class="campo">
        <label for="fecha-desde">Desde</label>
        <div class="control"><input id="fecha-desde" v-model="filtros.fecha_desde" type="date" @change="$emit('limpiar-error')" /></div>
      </div>
      <div class="campo">
        <label for="fecha-hasta">Hasta</label>
        <div class="control"><input id="fecha-hasta" v-model="filtros.fecha_hasta" type="date" @change="$emit('limpiar-error')" /></div>
      </div>
      <div class="campo">
        <label for="filtro-sector">Sector</label>
        <div class="control">
          <select id="filtro-sector" v-model="filtros.sector" :disabled="cargandoOpciones">
            <option value="">Todos los sectores</option>
            <option v-for="sector in opciones.sectores" :key="sector.id" :value="sector.id">{{ sector.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-comida">Tipo de comida</label>
        <div class="control">
          <select id="filtro-comida" v-model="filtros.tipo_comida" :disabled="cargandoOpciones">
            <option value="">Todas las comidas</option>
            <option v-for="comida in opciones.comidas" :key="comida.id" :value="comida.id">{{ comida.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-menu">Menú</label>
        <div class="control">
          <select id="filtro-menu" v-model="filtros.tipo_menu" :disabled="cargandoOpciones">
            <option value="">Todos los menús</option>
            <option v-for="menu in opciones.menus" :key="menu.id" :value="menu.id">{{ menu.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-condicion">Condición</label>
        <div class="control">
          <select id="filtro-condicion" v-model="filtros.condicion">
            <option v-for="condicion in condiciones" :key="condicion.id" :value="condicion.id">{{ condicion.nombre }}</option>
          </select>
        </div>
      </div>
      <div class="campo">
        <label for="filtro-estado">Estado de la solicitud</label>
        <div class="control">
          <select id="filtro-estado" v-model="filtros.estado">
            <option value="">Todos los estados</option>
            <option value="confirmado">Confirmado</option>
            <option value="autorizado">Autorizado</option>
            <option value="rechazado">Rechazado</option>
          </select>
        </div>
      </div>
      <div class="campo campo-agrupacion">
        <label for="filtro-agrupacion">Agrupar resultados por</label>
        <div class="control">
          <select id="filtro-agrupacion" v-model="filtros.agrupar_por">
            <option v-for="agrupacion in agrupaciones" :key="agrupacion.id" :value="agrupacion.id">{{ agrupacion.nombre }}</option>
          </select>
        </div>
      </div>
      <button type="submit" class="boton boton-primario boton-aplicar" :disabled="cargando">
        <IconoLinea nombre="buscar" /> Aplicar filtros
      </button>
    </form>
    <p v-if="error" class="aviso aviso-error mensaje-filtros" role="alert">{{ error }}</p>
  </section>

</template>
