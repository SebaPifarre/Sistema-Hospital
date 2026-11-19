<script setup>
    import { computed } from 'vue'
    import { diaCorto, fechaLarga, numeroDelDia } from '@/utils/fechas'
    import { esExcepcion, estadoDe } from '../estados'

    const props = defineProps({
        pedidos: { type: Array, required: true },
        dias: { type: Array, required: true },
        conteos: { type: Object, default: () => ({}) },
        seleccionada: { type: String, default: '' },
    })
    const emit = defineEmits(['abrir'])

    const filas = computed(() => {
        const porSector = new Map()
        for (const pedido of props.pedidos) {
            if (!porSector.has(pedido.sector)) porSector.set(pedido.sector, {})
            const desde = pedido.fecha_inicio.slice(0, 10)
            const hasta = (pedido.fecha_fin ?? pedido.fecha_inicio).slice(0, 10)
            for (const dia of props.dias) {
                if (dia >= desde && dia <= hasta) porSector.get(pedido.sector)[dia] = pedido
            }
        }
        return [...porSector]
            .sort(([a], [b]) => a.localeCompare(b))
            .map(([sector, porDia]) => ({
                sector,
                celdas: props.dias.map((dia) => ({ dia, pedido: porDia[dia] })),
            }))
    })

    function estado(pedido) {
        return pedido.estado.toLowerCase()
    }

    function detalle(pedido) {
        if (estado(pedido) === 'autorizado') {
            const autorizadas = pedido.solicitudes.filter(
                (s) => s.estado.toLowerCase() === 'autorizado',
            ).length
            return `${autorizadas} autoriz.`
        }
        if (estado(pedido) === 'rechazado') return 'Rechazado'
        const excepciones = pedido.solicitudes.filter(esExcepcion).length
        return excepciones ? `Revisar · ${excepciones} exc.` : 'Revisar'
    }

    function etiqueta(sector, dia, pedido) {
        return `${sector}, ${fechaLarga(dia)}: ${pedido.solicitudes.length} solicitudes, ${estadoDe(pedido).texto}`
    }
</script>

<template>
    <div class="desplazable">
        <table class="matriz">
            <thead>
                <tr>
                    <th scope="col">Sector</th>
                    <th
                        v-for="dia in dias"
                        :key="dia"
                        scope="col"
                        :class="{ elegido: dia === seleccionada }"
                    >
                        <span class="dia-nombre">{{ diaCorto(dia) }}</span>
                        <b class="numeros">{{ numeroDelDia(dia) }}</b>
                        <span v-if="conteos[dia]?.pendientes" class="por-revisar"
                            >{{ conteos[dia].pendientes }} por revisar</span
                        >
                    </th>
                </tr>
            </thead>
            <tbody>
                <tr v-for="fila in filas" :key="fila.sector">
                    <th scope="row">{{ fila.sector }}</th>
                    <td v-for="{ dia, pedido } in fila.celdas" :key="dia">
                        <button
                            v-if="pedido"
                            type="button"
                            class="celda"
                            :class="`celda-${estado(pedido)}`"
                            :aria-label="etiqueta(fila.sector, dia, pedido)"
                            @click="emit('abrir', pedido)"
                        >
                            <b class="numeros">{{ pedido.solicitudes.length }}</b>
                            <small>{{ detalle(pedido) }}</small>
                        </button>
                        <span v-else class="vacia" aria-label="Sin pedido">—</span>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>
</template>

<style scoped>
.desplazable {
    overflow-x: auto;
}

.matriz {
    width: 100%;
    min-width: 760px;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 14px;
}

.matriz thead th {
    padding: 10px 8px;
    font-size: 12.5px;
    font-weight: 650;
    color: var(--encabezado-tabla-texto, #eaf4f8);
    text-align: center;
    vertical-align: top;
    background: var(--encabezado-tabla, var(--marino));
}

.matriz thead th:first-child {
    padding-left: 22px;
    text-align: left;
    vertical-align: middle;
}

.matriz thead th.elegido {
    background: color-mix(in srgb, var(--encabezado-tabla, var(--marino)) 75%, #ffffff);
}

.dia-nombre {
    display: block;
    font-weight: 600;
}

.matriz thead b {
    display: block;
    font-size: 17px;
}

.por-revisar {
    display: inline-block;
    margin-top: 4px;
    padding: 1px 7px;
    font-size: 11px;
    color: var(--revisar);
    background: var(--revisar-fondo);
    border-radius: 999px;
    white-space: nowrap;
}

.matriz tbody th {
    padding: 8px 12px 8px 22px;
    font-weight: 650;
    text-align: left;
    white-space: nowrap;
}

.matriz thead th:first-child,
.matriz tbody th {
    position: sticky;
    left: 0;
    z-index: 1;
}

.matriz tbody th {
    background: var(--superficie);
}

.matriz td {
    padding: 6px;
}

.matriz tbody tr + tr th,
.matriz tbody tr + tr td {
    border-top: 1px solid var(--borde);
}

.celda,
.vacia {
    width: 100%;
    min-height: 54px;
    border-radius: 10px;
}

.celda {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    gap: 2px;
    padding: 8px 10px;
    font: inherit;
    text-align: left;
    border: 1px solid transparent;
    cursor: pointer;
}

.celda b {
    font-size: 16px;
    color: var(--texto);
}

.celda small {
    font-size: 12px;
    font-weight: 600;
}

.celda-confirmado {
    color: var(--revisar);
    background: var(--revisar-fondo);
    border-color: color-mix(in srgb, var(--revisar) 35%, transparent);
}

.celda-autorizado {
    color: var(--autorizado);
    background: var(--autorizado-fondo);
}

.celda-rechazado {
    color: var(--rechazado);
    background: var(--rechazado-fondo);
}

.celda:hover {
    border-color: currentColor;
}

.celda:focus-visible {
    outline: none;
    box-shadow: var(--foco);
}

.vacia {
    display: grid;
    place-items: center;
    color: var(--texto-tenue);
    border: 1px dashed var(--borde);
}
</style>
