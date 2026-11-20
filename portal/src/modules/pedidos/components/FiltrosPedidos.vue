<script setup>
import { ref, onMounted } from 'vue'
import { listarTiposComida, listarMenus } from '@/api/catalogos'

// Eventos que enviamos al componente padre.
const emit = defineEmits(['aplicar', 'limpiar'])

// Filtros seleccionados por el usuario.
const filtros = ref({
  fecha_desde: '',
  fecha_hasta: '',
  tipo_comida: '',
  tipo_menu: '',
  estado: ''
})

// Opciones de los selectores.
const tiposComida = ref([])
const tiposMenu = ref([])

// Estados de carga y errores.
const cargandoCatalogos = ref(false)
const errorCatalogos = ref('')
const errorFechas = ref('')

// Obtener las opciones de comida y menú desde el backend.
async function cargarCatalogos() {
  cargandoCatalogos.value = true
  errorCatalogos.value = ''

  try {
    const [comidas, menus] = await Promise.all([
      listarTiposComida(),
      listarMenus()
    ])

    tiposComida.value = comidas
    tiposMenu.value = menus

  } catch (error) {
    errorCatalogos.value =
      'No se pudieron cargar los tipos de comida y menú.'

  } finally {
    cargandoCatalogos.value = false
  }
}

// Validar que el rango de fechas sea correcto.
function validarFechas() {
  errorFechas.value = ''

  if (
    filtros.value.fecha_desde &&
    filtros.value.fecha_hasta &&
    filtros.value.fecha_desde > filtros.value.fecha_hasta
  ) {
    errorFechas.value =
      'La fecha desde no puede ser posterior a la fecha hasta.'

    return false
  }

  return true
}

// Aplicar los filtros seleccionados.
function aplicarFiltros() {
  if (!validarFechas()) return

  const filtrosAplicados = {}

  // Incluimos solo los filtros que tienen un valor.
  for (const [clave, valor] of Object.entries(filtros.value)) { // Object.entries() transforma las propiedades de un objeto en pares [clave, valor].
    // Recorremos esos pares y solo agrego los q tienen valor.
    if (valor !== '' && valor !== null) {
      filtrosAplicados[clave] = valor
    }
  }

  emit('aplicar', filtrosAplicados) // Le comunica al componente padre que el user quiere buscar pedidos utilizando estos filtros.
}

// Limpiar todos los filtros.
function limpiarFiltros() {
  filtros.value = {
    fecha_desde: '',
    fecha_hasta: '',
    tipo_comida: '',
    tipo_menu: '',
    estado: ''
  }

  errorFechas.value = ''

  emit('limpiar')
}

// Cargar los catálogos cuando se monta el componente.
onMounted(cargarCatalogos)
</script>

<template>
  <section class="filtros-pedidos">
    <h3>Filtrar pedidos</h3>

    <form @submit.prevent="aplicarFiltros">
      <div class="campos-filtros">

        <!-- FECHA DESDE -->
        <div class="campo">
          <label for="fecha-desde">Fecha desde</label>

          <input
            id="fecha-desde"
            v-model="filtros.fecha_desde"
            type="date"
          />
        </div>

        <!-- FECHA HASTA -->
        <div class="campo">
          <label for="fecha-hasta">Fecha hasta</label>

          <input
            id="fecha-hasta"
            v-model="filtros.fecha_hasta"
            type="date"
          />
        </div>

        <!-- TIPO DE COMIDA -->
        <div class="campo">
          <label for="tipo-comida">Tipo de comida</label>

          <select
            id="tipo-comida"
            v-model="filtros.tipo_comida"
            :disabled="cargandoCatalogos"
          >
            <option value="">Todas las comidas</option>

            <option
              v-for="comida in tiposComida"
              :key="comida.id"
              :value="comida.id"
            >
              {{ comida.nombre }}
            </option>
          </select>
        </div>

        <!-- TIPO DE MENÚ -->
        <div class="campo">
          <label for="tipo-menu">Tipo de menú</label>

          <select
            id="tipo-menu"
            v-model="filtros.tipo_menu"
            :disabled="cargandoCatalogos"
          >
            <option value="">Todos los menús</option>

            <option
              v-for="menu in tiposMenu"
              :key="menu.id"
              :value="menu.id"
            >
              {{ menu.nombre }}
            </option>
          </select>
        </div>

        <!-- ESTADO -->
        <div class="campo">
          <label for="estado">Estado</label>

          <select
            id="estado"
            v-model="filtros.estado"
          >
            <option value="">Todos los estados</option>
            <option value="confirmado">Confirmado</option>
            <option value="autorizado">Autorizado</option>
            <option value="rechazado">Rechazado</option>
          </select>
        </div>

      </div>

      <!-- ERRORES -->
      <p v-if="errorFechas" class="mensaje-error">
        {{ errorFechas }}
      </p>

      <p v-if="errorCatalogos" class="mensaje-error">
        {{ errorCatalogos }}
      </p>

      <!-- BOTONES -->
      <div class="acciones-filtros">
        <button type="submit" class="boton boton-primario">
          Buscar
        </button>

        <button
          type="button"
          class="boton boton-secundario"
          @click="limpiarFiltros"
        >
          Limpiar filtros
        </button>
      </div>

    </form>
  </section>
</template>

<style scoped>
.filtros-pedidos {
  background: var(--superficie);
  border: 1px solid var(--borde);
  border-radius: var(--radio);
  padding: 24px;
  margin-bottom: 24px;
  color: var(--texto);
}

.filtros-pedidos h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 20px;
  color: var(--texto);
}

.campos-filtros {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
}

.campo {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.campo label {
  font-size: 14px;
  font-weight: 600;
  color: var(--texto-suave);
}

.campo input,
.campo select {
  width: 100%;
  min-height: 44px;
  padding: 10px 12px;
  border: 1px solid var(--borde);
  border-radius: var(--radio-chico);
  background: var(--superficie);
  color: var(--texto);
  color-scheme: normal;
  font: inherit;
  font-size: 14px;
}

/* Ajusta los controles nativos del navegador al tema elegido. */
:global(:root[data-tema='oscuro']) .campo input,
:global(:root[data-tema='oscuro']) .campo select {
  color-scheme: dark;
}

.campo input:focus,
.campo select:focus {
  outline: none;
  border-color: var(--datos);
  box-shadow: var(--foco);
}

.campo input:disabled,
.campo select:disabled { opacity: 0.6; cursor: not-allowed; }

.acciones-filtros {
  display: flex;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 20px;
}

.mensaje-error {
  margin-top: 12px;
  color: var(--rechazado);
  font-size: 14px;
}

@media (max-width: 600px) {
  .acciones-filtros { flex-direction: column; }
  .acciones-filtros button { width: 100%; }
}
</style>