<script setup>
import { computed } from 'vue'

const props = defineProps({
  pedido: {
    type: Object,
    required: true
  }
})

const emit = defineEmits(['cerrar'])

// Solicitudes del pedido.
const solicitudes = computed(() => props.pedido.solicitudes ?? [])

// Resumen de cantidades.
const resumenCantidades = computed(
  () => props.pedido.resumen_cantidades ?? []
)

// Determinar si el pedido ya fue revisado.
const pedidoRevisado = computed(() => {
  const estado = props.pedido.estado?.toLowerCase()

  return estado === 'autorizado' || estado === 'rechazado'
})

// Formatear fechas recibidas del backend.
function formatearFecha(fecha) {
  if (!fecha) return '—'

  // Acepta YYYY-MM-DD y YYYY-MM-DDTHH:mm:ss.
  const coincidencia = fecha.match(/^(\d{4})-(\d{2})-(\d{2})/)

  if (coincidencia) {
    return `${coincidencia[3]}/${coincidencia[2]}/${coincidencia[1]}`
  }

  // Compatibilidad con fechas HTTP de Flask.
  const fechaConvertida = new Date(fecha)

  if (Number.isNaN(fechaConvertida.getTime())) return '—'

  return fechaConvertida.toLocaleDateString('es-AR', {
    timeZone: 'UTC'
  })
}

function cerrarModal() {
  emit('cerrar')
}
</script>

<template>
  <div class="fondo-modal" @click.self="cerrarModal">

    <div
      class="modal-detalle"
      role="dialog"
      aria-modal="true"
      aria-labelledby="titulo-detalle"
    >

      <!-- ENCABEZADO -->
      <header class="encabezado-modal">
        <div>
          <h2 id="titulo-detalle">
            Detalle del pedido #{{ pedido.id }}
          </h2>

          <p>Información completa del pedido</p>
        </div>

        <button
          type="button"
          class="boton-cerrar"
          aria-label="Cerrar detalle"
          @click="cerrarModal"
        >
          ×
        </button>
      </header>

      <div class="contenido-modal">

        <!-- INFORMACIÓN GENERAL -->
        <section class="seccion-detalle">
          <h3>Información general</h3>

          <div class="datos-generales">
            <div>
              <span class="etiqueta">Sector</span>
              <strong>{{ pedido.sector ?? '—' }}</strong>
            </div>

            <div>
              <span class="etiqueta">Fecha</span>
              <strong>{{ formatearFecha(pedido.fecha_inicio) }}</strong>
            </div>

            <div>
              <span class="etiqueta">Estado</span>
              <strong class="estado">
                {{ pedido.estado ?? '—' }}
              </strong>
            </div>
          </div>
        </section>

        <!-- SOLICITUDES -->
        <section class="seccion-detalle">
          <h3>Personas y comidas solicitadas</h3>

          <div v-if="solicitudes.length === 0" class="sin-datos">
            No hay solicitudes registradas.
          </div>

          <div v-else class="contenedor-tabla">
            <table class="tabla-detalle">
              <thead>
                <tr>
                  <th>Persona</th>
                  <th>DNI</th>
                  <th>Comida</th>
                  <th>Menú</th>
                  <th>Condición</th>
                  <th>Estado</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="solicitud in solicitudes"
                  :key="solicitud.id"
                >
                  <td>
                    {{ solicitud.nombre }}
                    {{ solicitud.apellido }}
                  </td>

                  <td>{{ solicitud.dni ?? '—' }}</td>

                  <td>{{ solicitud.tipo_comida }}</td>

                  <td>{{ solicitud.tipo_menu }}</td>

                  <td>
                    <span
                      class="etiqueta-condicion"
                      :class="{
                        excepcion:
                          solicitud.tipo_solicitud?.toLowerCase() ===
                          'excepcion'
                      }"
                    >
                      {{ solicitud.tipo_solicitud }}
                    </span>
                  </td>

                  <td>{{ solicitud.estado }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- CANTIDADES -->
        <section class="seccion-detalle">
          <h3>
            {{ pedidoRevisado
              ? 'Cantidades pedidas y autorizadas'
              : 'Resumen de cantidades pedidas'
            }}
          </h3>

          <div class="contenedor-tabla">
            <table class="tabla-detalle">
              <thead>
                <tr>
                  <th>Comida</th>
                  <th>Menú</th>
                  <th>Pedidas</th>

                  <th v-if="pedidoRevisado">
                    Autorizadas
                  </th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="item in resumenCantidades"
                  :key="`${item.tipo_comida}-${item.tipo_menu}`"
                >
                  <td>{{ item.tipo_comida }}</td>
                  <td>{{ item.tipo_menu }}</td>
                  <td>{{ item.cantidad_pedida }}</td>

                  <td v-if="pedidoRevisado">
                    {{ item.cantidad_autorizada ?? '—' }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <p v-if="!pedidoRevisado" class="aclaracion">
            Este pedido todavía no fue revisado por el
            Servicio de Alimentación.
          </p>

          <p v-else class="aclaracion">
            Las cantidades autorizadas son de solo lectura.
          </p>
        </section>

        <!-- MOTIVO DE RECHAZO -->
        <section
          v-if="pedido.estado?.toLowerCase() === 'rechazado'"
          class="seccion-detalle"
        >
          <h3>Motivo de rechazo</h3>

          <div class="aviso-rechazo">
            {{ pedido.motivo_rechazo || 'No se registró un motivo.' }}
          </div>
        </section>

      </div>

      <!-- PIE DEL MODAL -->
      <footer class="pie-modal">
        <button
          type="button"
          class="boton boton-secundario boton-volver"
          @click="cerrarModal"
        >
          Cerrar
        </button>
      </footer>

    </div>
  </div>
</template>

<style scoped>
.fondo-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: color-mix(in srgb, var(--tinta) 52%, transparent);
  backdrop-filter: blur(4px);
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.modal-detalle {
  width: min(100%, 1050px);
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  background: var(--superficie);
  color: var(--texto);
  border-radius: var(--radio);
  overflow: hidden;
}

.encabezado-modal {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 24px;
  border-bottom: 1px solid var(--borde);
}

.encabezado-modal h2 {
  margin: 0;
  font-size: 22px;
}

.encabezado-modal p {
  margin: 8px 0 0;
  color: var(--texto-suave);
}

.boton-cerrar {
  border: none;
  background: transparent;
  font-size: 30px;
  cursor: pointer;
  color: var(--texto-suave);
}

.contenido-modal {
  overflow-y: auto;
  padding: 24px;
}

.seccion-detalle {
  margin-bottom: 30px;
}

.seccion-detalle h3 {
  margin-bottom: 16px;
  font-size: 17px;
  color: var(--texto);
}

.datos-generales {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.datos-generales > div {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.etiqueta {
  color: var(--texto-suave);
  font-size: 13px;
}

.contenedor-tabla {
  overflow-x: auto;
}

.tabla-detalle {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.tabla-detalle th,
.tabla-detalle td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid var(--borde);
}

.tabla-detalle th {
  background: var(--superficie-suave);
  color: var(--texto);
}
.tabla-detalle tbody tr:hover { background: var(--superficie-suave); }

.etiqueta-condicion {
  display: inline-block;
  padding: 5px 10px;
  border-radius: 999px;
  background: var(--autorizado-fondo);
  color: var(--autorizado);
  font-weight: 600;
  font-size: 12px;
}

.etiqueta-condicion.excepcion {
  background: var(--excepcion-fondo);
  color: var(--excepcion);
}

.aviso-rechazo {
  background: var(--rechazado-fondo);
  border: 1px solid var(--rechazado);
  border-radius: 8px;
  padding: 14px;
  color: var(--rechazado);
}

.aclaracion {
  color: var(--texto-suave);
  font-size: 13px;
  margin-top: 12px;
}

.sin-datos {
  color: var(--texto-suave);
  padding: 20px 0;
}

.pie-modal {
  border-top: 1px solid var(--borde);
  padding: 16px 24px;
  display: flex;
  justify-content: flex-end;
}

.boton-volver {
  flex-shrink: 0;
}

@media (max-width: 700px) {
  .datos-generales {
    grid-template-columns: 1fr;
  }

  .encabezado-modal,
  .contenido-modal {
    padding: 16px;
  }
}
</style>