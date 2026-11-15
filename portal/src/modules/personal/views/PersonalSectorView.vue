<!-- Pantalla ppal. 
 
Obtener el sectorId mediante useUsuario().
Solicitar el personal mediante personalService.js.
Guardar los resultados en una variable reactiva.
Mostrar el listado.
Manejar los estados de carga y error.
-->

<script setup>
/**
 * Pantalla inicial de gestión del personal fijo del Jefe de Servicio.
 * Muestra únicamente personal activo de su sector.
 */

import { computed, onMounted, ref } from 'vue'
import { useUsuario } from '@/stores/useUsuario'
import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
import { obtenerPersonalActivoDelSector, obtenerTiposDeMenu } from '../services/personalService';

const { sectorId, sector } = useUsuario()

const personal = ref([])
const menus = ref([])
const cargando = ref(false)
const error = ref('')


const menusPorId = computed(() =>
  new Map(menus.value.map((menu) => [Number(menu.id), menu.nombre])),
)

/** Devuelve el nombre del menú asignado a una persona. */
function nombreMenu(persona) {
  return menusPorId.value.get(Number(persona.menu_id)) ?? 'Menú no especificado'
}


/** Consulta el personal y el catálogo de menús al entrar a la pantalla. */
async function cargarDatos() {
  cargando.value = true
  error.value = ''

  try {
    if (sectorId.value === null || sectorId.value === undefined) {
      throw new Error('No se pudo obtener el sector del Jefe de Servicio autenticado.')
    }

    const [personas, tiposDeMenu] = await Promise.all([
      obtenerPersonalActivoDelSector(sectorId.value),
      obtenerTiposDeMenu(),
    ])

    personal.value = personas
    menus.value = tiposDeMenu
  } catch (err) {
    error.value = err?.detalle ?? err?.message ?? 'No se pudo cargar el personal del sector.'
  } finally {
    cargando.value = false
  }
}

onMounted(cargarDatos)
</script>

<template>
    <section class="pantalla-personal">
        <EncabezadoPagina 
            icono="personal" 
            titulo="Personal del sector"
            :bajada="sector ? `Personal fijo activo de ${sector}` : 'Personal fijo activo de tu sector'"
        />

    <div v-if="cargando" class="tarjeta estado-listado" role="status" aria-live="polite">
      <span class="indicador-carga" aria-hidden="true"></span>
      <p>Cargando personal del sector…</p>
    </div>

    <div v-else-if="error" class="tarjeta estado-listado" role="alert">
      <p class="aviso aviso-error">{{ error }}</p>
      <button class="boton boton-secundario" type="button" @click="cargarDatos">
        Reintentar
      </button>
    </div>

    <div v-else-if="personal.length === 0" class="tarjeta estado-listado">
      <p class="vacio-titulo">Todavía no hay personal activo en este sector.</p>
      <p class="texto-suave">Cuando haya personas registradas, aparecerán en este listado.</p>
    </div>

    <div v-else class="listado-personal" aria-label="Personal fijo activo">
      <article v-for="persona in personal" :key="persona.id" class="tarjeta fila-personal">
        <div class="avatar-personal" aria-hidden="true">
          {{ persona.nombre?.charAt(0) }}{{ persona.apellido?.charAt(0) }}
        </div>
        <div class="datos-personal">
          <h2>{{ persona.nombre }} {{ persona.apellido }}</h2>
          <p>{{ nombreMenu(persona) }}</p>
        </div>
      </article>
    </div>

    <p v-if="!cargando && !error && personal.length" class="total-personal">
      {{ personal.length }} {{ personal.length === 1 ? 'persona activa' : 'personas activas' }}
    </p>
  </section>
</template>


<style scoped>
.pantalla-personal {
  width: min(100%, 1050px);
  margin: 0 auto;
}

.listado-personal {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.fila-personal {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
  padding: 16px 18px;
}

.avatar-personal {
  display: grid;
  place-items: center;
  flex: none;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  color: var(--marino);
  background: var(--revisar-fondo);
  font-weight: 750;
  text-transform: uppercase;
}

.datos-personal {
  min-width: 0;
}

.datos-personal h2 {
  overflow-wrap: anywhere;
  font-size: 1rem;
}

.datos-personal p,
.texto-suave {
  margin: 4px 0 0;
  color: var(--texto-suave);
  font-size: 0.9rem;
}

.estado-listado {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 12px;
  padding: 22px;
}

.estado-listado > p {
  margin: 0;
}

.vacio-titulo {
  font-weight: 650;
}

.total-personal {
  margin: 14px 2px 0;
  color: var(--texto-suave);
  font-size: 0.88rem;
}

.indicador-carga {
  width: 26px;
  height: 26px;
  border: 3px solid var(--borde);
  border-top-color: var(--datos);
  border-radius: 50%;
  animation: girar 0.8s linear infinite;
}

@keyframes girar {
  to { transform: rotate(360deg); }
}

@media (max-width: 767px) {
  .listado-personal {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>