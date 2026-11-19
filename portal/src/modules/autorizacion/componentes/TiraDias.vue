<script setup>
    /**
     * Tira de 14 días de la bandeja de Alimentación (GUIA-CSS 9.2; maqueta v3, páginas 29 y 30).
     *
     * Muestra dos semanas desde el lunes que le pasa la vista (por defecto, el de esta semana).
     * Cada día lleva puntos de estado: uno azul por pedido por revisar (hasta 3), uno verde si hay
     * autorizados y uno rojo si hay rechazados. Los días sin pedidos no se pueden abrir.
     *
     * En modo "dia" se marca el día elegido; en modo "semana", la semana entera.
     * No llama a la API: la vista le pasa los conteos de GET /api/authorization-dates.
     *
     * Uso:
     *   <TiraDias :desde="inicioTira" :conteos="conteos" :seleccionada="fecha" :modo="modo"
     *       @seleccionar="fecha = $event" />
     */
    import { computed } from 'vue'
    import {
        diaCorto,
        fechaLarga,
        finDeSemana,
        hoy,
        inicioDeSemana,
        numeroDelDia,
        rangoDeFechas,
        sumarDias,
    } from '@/utils/fechas'

    const props = defineProps({
        desde: { type: String, default: () => inicioDeSemana(hoy()) }, // lunes del primer día de la tira
        conteos: { type: Object, default: () => ({}) }, // { "AAAA-MM-DD": { pendientes, autorizados, rechazados } }
        seleccionada: { type: String, required: true }, // "AAAA-MM-DD"
        modo: { type: String, default: 'dia' }, // "dia" o "semana"
    })
    const emit = defineEmits(['seleccionar'])

    const fechaDeHoy = hoy()
    const dias = computed(() => rangoDeFechas(props.desde, sumarDias(props.desde, 13)))

    const semanaElegida = computed(() => ({
        desde: inicioDeSemana(props.seleccionada),
        hasta: finDeSemana(props.seleccionada),
    }))

    function conteo(fecha) {
        return props.conteos[fecha] ?? { pendientes: 0, autorizados: 0, rechazados: 0 }
    }

    function tienePedidos(fecha) {
        const c = conteo(fecha)
        return c.pendientes + c.autorizados + c.rechazados > 0
    }

    function clases(fecha) {
        return {
            elegido: props.modo === 'dia' && fecha === props.seleccionada,
            'en-semana':
                props.modo === 'semana' &&
                fecha >= semanaElegida.value.desde &&
                fecha <= semanaElegida.value.hasta,
            hoy: fecha === fechaDeHoy,
            vacio: !tienePedidos(fecha),
        }
    }

    function descripcion(fecha) {
        if (!tienePedidos(fecha)) return `${fechaLarga(fecha)}: sin pedidos`
        const c = conteo(fecha)
        const partes = [
            c.pendientes && `${c.pendientes} por revisar`,
            c.autorizados &&
                `${c.autorizados} ${c.autorizados === 1 ? 'autorizado' : 'autorizados'}`,
            c.rechazados && `${c.rechazados} ${c.rechazados === 1 ? 'rechazado' : 'rechazados'}`,
        ].filter(Boolean)
        return `${fechaLarga(fecha)}: ${partes.join(', ')}`
    }
</script>

<template>
    <div class="tira">
        <button
            v-for="fecha in dias"
            :key="fecha"
            type="button"
            class="dia-tira"
            :class="clases(fecha)"
            :disabled="!tienePedidos(fecha)"
            :aria-label="descripcion(fecha)"
            :aria-pressed="modo === 'dia' && fecha === seleccionada"
            @click="emit('seleccionar', fecha)"
        >
            <small>{{ diaCorto(fecha) }}</small>
            <b>{{ numeroDelDia(fecha) }}</b>
            <span class="puntos" aria-hidden="true">
                <i v-for="n in Math.min(conteo(fecha).pendientes, 3)" :key="n" />
                <i v-if="conteo(fecha).autorizados" class="autorizado" />
                <i v-if="conteo(fecha).rechazados" class="rechazado" />
            </span>
        </button>
    </div>

    <p class="referencias">
        <span><i /> Por revisar</span>
        <span><i class="autorizado" /> Autorizados</span>
        <span><i class="rechazado" /> Rechazados</span>
    </p>
</template>

<style scoped>
/*
 * Tira de días (GUIA-CSS 9.2; dummy: .strip y .sday). Mobile first: muestra una semana
 * (7 días) y desde 1025 px las dos (14), como pide la guía en "Responsive".
 *
 * Los textos secundarios van en --texto-suave: --texto-tenue no tiene contraste suficiente sobre blanco.
 */

.tira {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 6px;
}

.dia-tira:nth-child(n + 8) {
    display: none;
}

@media (min-width: 1025px) {
    .tira {
        grid-template-columns: repeat(14, minmax(0, 1fr));
    }

    .dia-tira:nth-child(n + 8) {
        display: flex;
    }
}

.dia-tira {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1px;
    min-height: 44px;
    padding: 7px 0 8px;
    font: inherit;
    color: var(--texto);
    background: var(--superficie);
    border: 1.5px solid var(--borde);
    border-radius: var(--radio-chico);
    cursor: pointer;
    transition:
        background-color 0.15s,
        border-color 0.15s,
        color 0.15s;
}

.dia-tira small {
    font-size: 11px;
    font-weight: 700;
    color: var(--texto-suave);
}

.dia-tira b {
    font-size: 17px;
    font-weight: 720;
    font-stretch: 110%;
    font-variant-numeric: tabular-nums;
}

/* si los puntos no entran en una fila (pantallas muy angostas), pasan a una segunda fila */
.puntos {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 3px;
    max-width: 100%;
    min-height: 7px;
    margin-top: 3px;
}

.puntos i,
.referencias i {
    width: 6px;
    height: 6px;
    background: var(--datos);
    border-radius: 50%;
}

/* en celular el día mide ~42 px: los puntos se achican para que entren los 5 (3 por revisar, autorizado y rechazado) */
@media (max-width: 767px) {
    .puntos {
        gap: 2px;
    }

    .puntos i {
        width: 5px;
        height: 5px;
    }
}

.puntos i.autorizado,
.referencias i.autorizado {
    background: var(--autorizado-solido);
}

.puntos i.rechazado,
.referencias i.rechazado {
    background: var(--rechazado-solido);
}

.dia-tira.vacio {
    color: var(--texto-tenue);
    background: transparent;
    border-style: dashed;
    cursor: default;
}

.dia-tira.vacio small {
    color: inherit;
}

.dia-tira.hoy:not(.elegido) {
    border-color: var(--datos);
}

.dia-tira.en-semana:not(.elegido) {
    background: var(--celeste-fondo);
    border-color: transparent;
}

.dia-tira.elegido {
    color: var(--sobre-activo);
    background: var(--activo);
    border-color: var(--activo);
}

.dia-tira.elegido small {
    color: inherit;
    opacity: 0.8;
}

.dia-tira.elegido .puntos i {
    background: var(--sobre-activo);
}

.referencias {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px 14px;
    margin: 10px 0 0;
    font-size: 12.5px;
    color: var(--texto-suave);
}

.referencias span {
    display: inline-flex;
    align-items: center;
    gap: 6px;
}
</style>
