<script setup>
    import { computed } from 'vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import { COMIDAS } from '@/utils/comidas'
    import { fechaHora } from '@/utils/fechas'
    import { esExcepcion, estadoDe } from '../estados'

    const props = defineProps({
        pedidos: { type: Array, required: true },
        delDia: { type: Array, required: true },
    })
    const emit = defineEmits(['abrir'])

    function autorizado(item) {
        return item.estado.toLowerCase() === 'autorizado'
    }

    function contar(solicitudes) {
        return { pedidas: solicitudes.length, autorizadas: solicitudes.filter(autorizado).length }
    }

    function resumen(solicitudes, conAutorizadas) {
        return {
            conAutorizadas,
            ...contar(solicitudes),
            excepciones: solicitudes.filter(esExcepcion).length,
            comidas: COMIDAS.map((comida) => ({
                ...comida,
                ...contar(
                    solicitudes.filter((s) => s.tipo_comida.trim().toLowerCase() === comida.id),
                ),
            })),
            menus: [...new Set(solicitudes.map((s) => s.tipo_menu))].map((menu) => ({
                menu,
                ...contar(solicitudes.filter((s) => s.tipo_menu === menu)),
            })),
        }
    }

    function cantidad(fila, item) {
        return fila.conAutorizadas ? `${item.autorizadas} de ${item.pedidas}` : `${item.pedidas}`
    }

    const filas = computed(() =>
        props.pedidos.map((pedido) => ({
            pedido,
            ...resumen(pedido.solicitudes, autorizado(pedido)),
        })),
    )

    const total = computed(() =>
        resumen(
            props.delDia.flatMap((pedido) => pedido.solicitudes),
            props.delDia.some(autorizado),
        ),
    )
</script>

<template>
    <table class="lista-pedidos">
        <thead>
            <tr>
                <th scope="col">Sector</th>
                <th scope="col">Solicitudes</th>
                <th scope="col">Por comida</th>
                <th scope="col">Por menú</th>
                <th scope="col">Estado</th>
                <th scope="col"><span class="oculto">Acciones</span></th>
            </tr>
        </thead>
        <tbody>
            <tr
                v-for="fila in filas"
                :key="fila.pedido.pedido_id"
                @click="emit('abrir', fila.pedido)"
            >
                <td class="col-sector">
                    <b>{{ fila.pedido.sector }}</b>
                    <small>modificado {{ fechaHora(fila.pedido.ultima_modificacion) }}</small>
                </td>

                <td class="col-solicitudes">
                    <b class="numeros">{{ cantidad(fila, fila) }}</b>
                    <span v-if="fila.excepciones" class="pastilla pastilla-excepcion"
                        >{{ fila.excepciones }} exc.</span
                    >
                </td>

                <td class="col-comidas">
                    <span
                        v-for="comida in fila.comidas"
                        :key="comida.id"
                        class="comida"
                        :class="[`comida-${comida.id}`, { cero: !comida.pedidas }]"
                        :title="comida.nombre"
                    >
                        <IconoLinea :nombre="comida.icono" :tamano="15" />
                        <span class="numeros">{{ cantidad(fila, comida) }}</span>
                        <span class="oculto">{{ comida.nombre }}</span>
                    </span>
                </td>

                <td class="col-menus">
                    <dl class="menus">
                        <template v-for="m in fila.menus" :key="m.menu">
                            <dt>{{ m.menu }}</dt>
                            <dd class="numeros">{{ cantidad(fila, m) }}</dd>
                        </template>
                    </dl>
                </td>

                <td class="col-estado">
                    <span class="pastilla" :class="estadoDe(fila.pedido).clase">{{
                        estadoDe(fila.pedido).texto
                    }}</span>
                </td>

                <td class="col-abrir">
                    <button
                        type="button"
                        class="boton-abrir"
                        :aria-label="`Revisar el pedido de ${fila.pedido.sector}`"
                        @click.stop="emit('abrir', fila.pedido)"
                    >
                        <IconoLinea nombre="flecha" />
                    </button>
                </td>
            </tr>
        </tbody>
        <tfoot v-if="delDia.length > 1">
            <tr>
                <td class="col-sector"><b>Total del día</b></td>

                <td class="col-solicitudes">
                    <b class="numeros">{{ cantidad(total, total) }}</b>
                    <span v-if="total.excepciones" class="pastilla pastilla-excepcion"
                        >{{ total.excepciones }} exc.</span
                    >
                </td>

                <td class="col-comidas">
                    <span
                        v-for="comida in total.comidas"
                        :key="comida.id"
                        class="comida"
                        :class="[`comida-${comida.id}`, { cero: !comida.pedidas }]"
                        :title="comida.nombre"
                    >
                        <IconoLinea :nombre="comida.icono" :tamano="15" />
                        <span class="numeros">{{ cantidad(total, comida) }}</span>
                        <span class="oculto">{{ comida.nombre }}</span>
                    </span>
                </td>

                <td class="col-menus">
                    <dl class="menus">
                        <template v-for="m in total.menus" :key="m.menu">
                            <dt>{{ m.menu }}</dt>
                            <dd class="numeros">{{ cantidad(total, m) }}</dd>
                        </template>
                    </dl>
                </td>

                <td></td>
                <td></td>
            </tr>
        </tfoot>
    </table>
</template>

<style scoped>

.lista-pedidos {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    font-size: 15px;
}

.lista-pedidos th {
    padding: 12px 14px;
    font-size: 12.5px;
    font-weight: 650;
    color: var(--encabezado-tabla-texto, #eaf4f8);
    text-align: left;
    white-space: nowrap;
    background: var(--encabezado-tabla, var(--marino));
}

.lista-pedidos th:first-child {
    padding-left: 22px;
    border-top-left-radius: 15px;
}

.lista-pedidos th:last-child {
    padding-right: 22px;
    border-top-right-radius: 15px;
}

.lista-pedidos td {
    padding: 13px 14px;
    vertical-align: middle;
    border-bottom: 1px solid var(--borde);
}

.lista-pedidos td:first-child {
    padding-left: 22px;
}

.lista-pedidos td:last-child {
    padding-right: 22px;
}

.lista-pedidos tbody tr:last-child td {
    border-bottom: 0;
}

.lista-pedidos tbody tr {
    cursor: pointer;
}

.lista-pedidos tbody tr:hover td {
    background: color-mix(in srgb, var(--celeste-fondo) 55%, var(--superficie));
}

.lista-pedidos tfoot td {
    background: var(--hundido);
    border-top: 2px solid var(--borde);
    border-bottom: 0;
}

.col-sector b {
    display: block;
}

.col-sector small {
    font-size: 13px;
    color: var(--texto-suave);
}

.col-solicitudes {
    white-space: nowrap;
}

.col-solicitudes .pastilla {
    margin-left: 8px;
}

.col-comidas,
.col-menus {
    font-size: 14px;
}

.comida {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    margin-right: 12px;
    white-space: nowrap;
}

.comida.cero {
    opacity: 0.4;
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

.col-menus {
    color: var(--texto-suave);
}

.menus {
    display: grid;
    grid-template-columns: max-content max-content;
    gap: 2px 12px;
    margin: 0;
}

.menus dd {
    margin: 0;
    font-weight: 600;
    color: var(--texto);
}

.col-abrir {
    width: 1%;
    text-align: right;
}

.boton-abrir {
    display: inline-grid;
    place-items: center;
    width: 36px;
    height: 36px;
    color: var(--texto-suave);
    background: none;
    border: 0;
    border-radius: 9px;
    cursor: pointer;
    transform: rotate(-90deg);
}

.boton-abrir:hover {
    background: var(--hundido);
}

.oculto {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
}

@media (max-width: 767px) {
    .lista-pedidos thead {
        display: none;
    }

    .lista-pedidos,
    .lista-pedidos tbody,
    .lista-pedidos tfoot {
        display: block;
    }

    .lista-pedidos tbody tr,
    .lista-pedidos tfoot tr {
        display: grid;
        grid-template-columns: 1fr auto;
        gap: 6px 12px;
        padding: 14px 16px;
        border-bottom: 1px solid var(--borde);
    }

    .lista-pedidos tbody tr:last-child {
        border-bottom: 0;
    }

    .lista-pedidos tfoot tr {
        background: var(--hundido);
        border-top: 2px solid var(--borde);
        border-bottom: 0;
    }

    .lista-pedidos tfoot td {
        background: none;
        border: 0;
    }

    .lista-pedidos td,
    .lista-pedidos td:first-child,
    .lista-pedidos td:last-child {
        padding: 0;
        border: 0;
    }

    .col-sector {
        grid-area: 1 / 1;
    }

    .col-estado {
        grid-area: 1 / 2;
        text-align: right;
    }

    .col-solicitudes {
        grid-area: 2 / 1;
    }

    .col-abrir {
        grid-area: 2 / 2;
        justify-self: end;
        width: auto; /* el 1% de la tabla dejaba el › afuera de la tarjeta */
    }

    .col-comidas {
        grid-area: 3 / 1 / 4 / 3;
    }

    .col-menus {
        grid-area: 4 / 1 / 5 / 3;
    }
}
</style>