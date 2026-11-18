<script setup>
    /**
     * Confirmar la autorización (maqueta v3, página 34): antes de autorizar se ve cuántas
     * solicitudes se pidieron y cuántas se autorizan, por comida y por menú.
     *
     * No llama a la API: avisa "confirmar" o "volver" y la pantalla 13 hace el resto.
     * Mismo armado que los modales de Personal (fondo oscuro, role="dialog").
     */
    import { computed, onMounted, ref } from 'vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import { COMIDAS } from '@/utils/comidas'

    const props = defineProps({
        titulo: { type: String, required: true }, // "Laboratorio, jueves 19 de noviembre"
        solicitudes: { type: Array, required: true }, // todas las del pedido
        marcadas: { type: Set, required: true }, // solicitud_id de las que se autorizan
        enviando: { type: Boolean, default: false },
    })
    const emit = defineEmits(['confirmar', 'volver'])

    const MENUS = ['General', 'Vegetariano', 'Celíaco']

    const dialogo = ref(null)

    // una fila por comida: { comida, pedidas, autorizadas, menus: [...] }
    const filas = computed(() =>
        COMIDAS.map((comida) => ({
            comida,
            ...contar(props.solicitudes.filter((s) => s.tipo_comida.toLowerCase() === comida.id)),
        })),
    )
    const total = computed(() => contar(props.solicitudes))

    // de una lista de solicitudes: cuántas se pidieron y cuántas se autorizan, en total y por menú
    function contar(solicitudes) {
        const autorizadas = solicitudes.filter((s) => props.marcadas.has(s.solicitud_id))
        return {
            pedidas: solicitudes.length,
            autorizadas: autorizadas.length,
            menus: MENUS.map((menu) => ({
                menu,
                pedidas: solicitudes.filter((s) => s.tipo_menu === menu).length,
                autorizadas: autorizadas.filter((s) => s.tipo_menu === menu).length,
            })),
        }
    }

    // "(−2)" si se autorizan menos de las que se pidieron
    function diferencia(fila) {
        const faltan = fila.pedidas - fila.autorizadas
        return faltan > 0 ? `(−${faltan})` : ''
    }

    function volver() {
        if (!props.enviando) emit('volver')
    }

    // al abrir, el foco pasa al diálogo: así el teclado y el lector de pantalla quedan adentro
    onMounted(() => dialogo.value.focus())
</script>

<template>
    <div class="fondo-modal" @click.self="volver" @keydown.esc="volver">
        <div
            ref="dialogo"
            class="dialogo tarjeta"
            role="dialog"
            aria-modal="true"
            aria-labelledby="titulo-confirmar"
            tabindex="-1"
        >
            <h2 id="titulo-confirmar">
                Autorizar {{ total.autorizadas }}
                {{ total.autorizadas === 1 ? 'solicitud' : 'solicitudes' }}
            </h2>
            <p class="subtitulo">{{ titulo }}</p>

            <div class="desplazable">
                <table class="totales">
                    <caption class="oculto">
                        Pedidas y autorizadas por comida. Por menú: autorizadas sobre pedidas.
                    </caption>
                    <thead>
                        <tr>
                            <th scope="col">Comida</th>
                            <th scope="col">Pedidas</th>
                            <th scope="col">Autorizadas</th>
                            <th v-for="menu in MENUS" :key="menu" scope="col">{{ menu }}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr
                            v-for="fila in filas"
                            :key="fila.comida.id"
                            :class="{ cero: !fila.pedidas }"
                        >
                            <th scope="row">
                                <span class="comida" :class="`comida-${fila.comida.id}`">
                                    <IconoLinea :nombre="fila.comida.icono" :tamano="16" />
                                    {{ fila.comida.nombre }}
                                </span>
                            </th>
                            <td>{{ fila.pedidas }}</td>
                            <td>
                                <b>{{ fila.autorizadas }}</b>
                                <span class="diferencia">{{ diferencia(fila) }}</span>
                            </td>
                            <td v-for="m in fila.menus" :key="m.menu">
                                <b>{{ m.autorizadas }}</b
                                >/{{ m.pedidas }}
                            </td>
                        </tr>
                    </tbody>
                    <tfoot>
                        <tr>
                            <th scope="row">Total</th>
                            <td>{{ total.pedidas }}</td>
                            <td>
                                <b class="total-autorizadas">{{ total.autorizadas }}</b>
                                <span class="diferencia">{{ diferencia(total) }}</span>
                            </td>
                            <td v-for="m in total.menus" :key="m.menu">
                                <b>{{ m.autorizadas }}</b
                                >/{{ m.pedidas }}
                            </td>
                        </tr>
                    </tfoot>
                </table>
            </div>

            <div class="acciones">
                <button
                    type="button"
                    class="boton boton-secundario"
                    :disabled="enviando"
                    @click="volver"
                >
                    Volver
                </button>
                <button
                    type="button"
                    class="boton boton-primario"
                    :disabled="enviando"
                    @click="emit('confirmar')"
                >
                    {{ enviando ? 'Autorizando…' : 'Confirmar autorización' }}
                </button>
            </div>
        </div>
    </div>
</template>

<style scoped>
.fondo-modal {
    position: fixed;
    inset: 0;
    z-index: 1000;
    display: grid;
    place-items: center;
    padding: 20px;
    background: rgb(13 42 71 / 55%);
}

.dialogo {
    width: min(100%, 640px);
    max-height: calc(100dvh - 40px);
    overflow-y: auto;
    padding: 24px;
}

.dialogo:focus {
    outline: none;
}

.dialogo h2 {
    margin: 0;
    font-size: 1.2rem;
}

.subtitulo {
    margin: 4px 0 18px;
    color: var(--texto-suave);
}

.subtitulo::first-letter {
    text-transform: uppercase;
}

/* ---------- tabla de totales ---------- */

.desplazable {
    overflow-x: auto;
}

.totales {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 14.5px;
    font-variant-numeric: tabular-nums;
    border: 1px solid var(--borde);
    border-radius: 14px;
}

.totales th,
.totales td {
    padding: 11px 14px;
    text-align: right;
    white-space: nowrap;
    border-bottom: 1px solid var(--borde);
}

.totales th:first-child {
    text-align: left;
}

.totales thead th {
    font-size: 12.5px;
    font-weight: 650;
    color: var(--encabezado-tabla-texto, #eaf4f8);
    background: var(--encabezado-tabla, var(--marino));
}

.totales thead th:first-child {
    border-top-left-radius: 13px;
}

.totales thead th:last-child {
    border-top-right-radius: 13px;
}

.totales tbody th {
    font-weight: 500;
}

.totales tfoot th,
.totales tfoot td {
    border-bottom: 0;
}

.totales tfoot th {
    font-weight: 700;
}

.cero {
    opacity: 0.45;
}

.comida {
    display: inline-flex;
    align-items: center;
    gap: 8px;
}

.comida-desayuno :deep(svg) {
    color: var(--desayuno);
}
.comida-almuerzo :deep(svg) {
    color: var(--almuerzo);
}
.comida-merienda :deep(svg) {
    color: var(--merienda);
}
.comida-cena :deep(svg) {
    color: var(--cena);
}

.diferencia {
    margin-left: 4px;
    color: var(--texto-suave);
}

.total-autorizadas {
    font-size: 16px;
    color: var(--autorizado);
}

.acciones {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 20px;
}

.oculto {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
}

/* ---------- celular ---------- */

@media (max-width: 767px) {
    .fondo-modal {
        padding: 12px;
    }

    .dialogo {
        padding: 18px 16px;
    }

    .totales th,
    .totales td {
        padding: 10px;
    }

    .acciones .boton {
        flex: 1;
    }
}
</style>
