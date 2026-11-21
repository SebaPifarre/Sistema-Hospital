<script setup>
import { computed } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { COMIDAS } from '@/utils/comidas'


const props = defineProps({
  pedido: {
    type: Object,
    required: true
  },

  errorCorte: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['cerrar', 'modificar', 'eliminar'])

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

/** Agrupa las cantidades por tipo de comida y suma los totales pedidos y autorizados. */
const cantidadesPorComida = computed(() => {
  return COMIDAS.map(comida => {
    const items = resumenCantidades.value.filter(
      item => item.tipo_comida?.trim().toLowerCase() === comida.id
    )

    return {
      ...comida,
      items,
      totalPedido: items.reduce(
        (total, item) => total + item.cantidad_pedida,
        0
      ),
      totalAutorizado: items.reduce(
        (total, item) => total + (item.cantidad_autorizada ?? 0),
        0
      )
    }
  }).filter(comida => comida.items.length > 0)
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

/** Emite el evento de cierre del modal de detalle. */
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

        <!-- Una tarjeta por tipo de comida -->
        <div
            v-for="comida in cantidadesPorComida"
            :key="comida.id"
            class="grupo-comida"
            :class="`grupo-${comida.id}`"
        >

            <!-- Encabezado de cada comida -->
            <div class="encabezado-comida">

            <div class="titulo-comida">

                <!-- Ícono SVG del módulo de autorización -->
                <span class="icono-comida">
                <IconoLinea
                    :nombre="comida.icono"
                    :tamano="22"
                />
                </span>

                <h4>{{ comida.nombre }}</h4>

            </div>

            <!-- Cantidad total pedida para esta comida -->
            <span class="total-comida">
                {{ comida.totalPedido }} pedidas
            </span>

            </div>

            <!-- Cantidades discriminadas por menú -->
            <div class="contenedor-tabla">

            <table class="tabla-detalle">

                <thead>
                <tr>
                    <th>Menú</th>
                    <th>Pedidas</th>
                    <th v-if="pedidoRevisado">Autorizadas</th>
                </tr>
                </thead>

                <tbody>
                <tr
                    v-for="item in comida.items"
                    :key="`${comida.id}-${item.tipo_menu}`"
                >
                    <td>{{ item.tipo_menu }}</td>

                    <td>{{ item.cantidad_pedida }}</td>

                    <td v-if="pedidoRevisado">
                    {{ item.cantidad_autorizada ?? '—' }}
                    </td>
                </tr>
                </tbody>

                <!-- Total por tipo de comida -->
                <tfoot>
                <tr>
                    <td><strong>Total</strong></td>

                    <td>
                    <strong>{{ comida.totalPedido }}</strong>
                    </td>

                    <td v-if="pedidoRevisado">
                    <strong>{{ comida.totalAutorizado }}</strong>
                    </td>
                </tr>
                </tfoot>

            </table>

            </div>

        </div>

        <!-- Aclaración según el estado del pedido -->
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
      <!-- Error de horario de corte -->
      <div
        v-if="errorCorte"
        class="aviso-corte"
        role="alert"
      >
        <strong>⚠️ Operación no disponible</strong>

        <p>{{ errorCorte }}</p>
      </div>

      <footer class="pie-modal">

        <button
          v-if="pedido.estado?.trim().toLowerCase() === 'confirmado'"
          type="button"
          class="boton boton-secundario"
          @click="emit('modificar', pedido)"
        >
          Modificar
        </button>

        <button
          v-if="pedido.estado?.trim().toLowerCase() === 'confirmado'"
          type="button"
          class="boton boton-secundario"
          @click="emit('eliminar', pedido)"
        >
          Eliminar
        </button>


        <button
          type="button"
          class="boton boton-secundario"
          @click="emit('cerrar')"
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


.aviso-corte {
  margin: 16px 24px;
  padding: 14px 16px;

  border: 1px solid #dc2626;
  border-left: 4px solid #dc2626;
  border-radius: 8px;

  background-color: #fee2e2;
  color: #991b1b;
}

.aviso-corte strong {
  display: block;
  margin-bottom: 6px;
  font-weight: 700;
}

.aviso-corte p {
  margin: 0;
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

/* Resumen agrupado por comida: usa los íconos SVG ya existentes. */
.grupo-comida {
  border: 1px solid var(--borde);
  border-radius: var(--radio-chico);
  overflow: hidden;
  margin: 0 0 16px;
  background: var(--superficie);
}
.encabezado-comida {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 16px;
  border-bottom: 1px solid var(--borde);
}
.titulo-comida { display: flex; align-items: center; gap: 10px; min-width: 0; }
.titulo-comida h4 { margin: 0; font-size: 1rem; color: var(--texto); }
.icono-comida {
  display: inline-flex;
  justify-content: center;
  align-items: center;
  width: 38px;
  height: 38px;
  border-radius: var(--radio-chico);
  flex: none;
}
.total-comida { font-size: .88rem; font-weight: 700; color: var(--texto); white-space: nowrap; }
.grupo-desayuno .encabezado-comida { background: color-mix(in srgb, var(--desayuno) 13%, var(--superficie)); }
.grupo-desayuno .icono-comida { color: var(--desayuno); background: color-mix(in srgb, var(--desayuno) 12%, var(--superficie)); }
.grupo-almuerzo .encabezado-comida { background: color-mix(in srgb, var(--almuerzo) 13%, var(--superficie)); }
.grupo-almuerzo .icono-comida { color: var(--almuerzo); background: color-mix(in srgb, var(--almuerzo) 12%, var(--superficie)); }
.grupo-merienda .encabezado-comida { background: color-mix(in srgb, var(--merienda) 13%, var(--superficie)); }
.grupo-merienda .icono-comida { color: var(--merienda); background: color-mix(in srgb, var(--merienda) 12%, var(--superficie)); }
.grupo-cena .encabezado-comida { background: color-mix(in srgb, var(--cena) 13%, var(--superficie)); }
.grupo-cena .icono-comida { color: var(--cena); background: color-mix(in srgb, var(--cena) 12%, var(--superficie)); }
.grupo-comida .tabla-detalle th { background: var(--superficie-suave); }
.grupo-comida .tabla-detalle tfoot { background: var(--superficie-suave); color: var(--texto); }
.grupo-comida .tabla-detalle tfoot td { border-top: 1px solid var(--borde); }
@media (max-width: 600px) {
  .encabezado-comida { padding: 10px 12px; }
  .total-comida { font-size: .78rem; }
}

</style>