<script setup>
    /**
     * Pantalla 13: revisar un pedido (maqueta v3, páginas 33 y 36).
     *
     * Una fila por persona y una columna por comida. Cada solicitud se marca (✓, se autoriza) o
     * no (✕). Al abrir, vienen marcadas las regulares; si el pedido ya estaba autorizado, las que
     * estaban autorizadas (es una corrección). La "E" es una excepción: superó el cupo del sector.
     *
     * Si el pedido no se puede tocar (día anterior, rechazado o con entregas), todo queda en solo lectura.
     * Si cambió mientras se revisaba, la API responde 409: el cliente muestra el aviso y el pedido
     * se recarga solo, como pide el enunciado.
     *
     * Antes de autorizar se abre DialogoConfirmar con los totales.
     * «Rechazar» abre DialogoRechazo, con el motivo obligatorio.
     */
    import { computed, onMounted, ref } from 'vue'
    import { useRouter } from 'vue-router'
    import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import DialogoConfirmar from '../componentes/DialogoConfirmar.vue'
    import DialogoRechazo from '../componentes/DialogoRechazo.vue'
    import { useAvisosStore } from '@/stores/avisos'
    import { COMIDAS } from '@/utils/comidas'
    import { fechaHora, fechaLarga, formatoCorto } from '@/utils/fechas'
    import { autorizarPedido, obtenerPedido } from '../servicio'
    import { esExcepcion, estadoDe } from '../estados'

    const props = defineProps({
        id: { type: Number, required: true }, // pedido_id (lo pone rutas.js desde la URL)
    })

    const router = useRouter()
    const avisos = useAvisosStore()

    const pedido = ref(null)
    const cargando = ref(true)
    const errorCarga = ref('') // '', 'no-existe' o 'error'
    const marcadas = ref(new Set()) // solicitud_id de las que se autorizan
    const enviando = ref(false)
    const confirmando = ref(false) // el diálogo de confirmación está abierto
    const botonAutorizar = ref(null)
    const rechazando = ref(false) // la ventanita de rechazo está abierta
    const botonRechazar = ref(null)

    const solicitudes = computed(() => pedido.value?.solicitudes ?? [])
    const excepciones = computed(() => solicitudes.value.filter(esExcepcion).length)
    const fechaDelPedido = computed(() => pedido.value?.fecha_inicio.slice(0, 10))
    const porRevisar = computed(() => pedido.value?.estado.toLowerCase() === 'confirmado')

    const titulo = computed(() => {
        const desde = pedido.value.fecha_inicio.slice(0, 10)
        const hasta = (pedido.value.fecha_fin ?? pedido.value.fecha_inicio).slice(0, 10)
        const cuando =
            desde === hasta ? fechaLarga(desde) : `${formatoCorto(desde)} al ${formatoCorto(hasta)}`
        return `${pedido.value.sector}, ${cuando}`
    })

    // "8 solicitudes · 1 excepción · modificado 18/11 19:45"
    const resumen = computed(() => {
        const cantidad = solicitudes.value.length
        const exc = excepciones.value
        return [
            `${cantidad} ${cantidad === 1 ? 'solicitud' : 'solicitudes'}`,
            `${exc} ${exc === 1 ? 'excepción' : 'excepciones'}`,
            `modificado ${fechaHora(pedido.value.ultima_modificacion)}`,
        ].join(' · ')
    })

    // la grilla: un bloque por día (hoy el backend todavía puede crear pedidos de varios días),
    // y en cada día una fila por persona con la solicitud de cada comida
    const dias = computed(() => {
        const porDia = new Map()
        for (const s of solicitudes.value) {
            const dia = s.fecha_para_retiro.slice(0, 10)
            if (!porDia.has(dia)) porDia.set(dia, new Map())
            const personas = porDia.get(dia)
            if (!personas.has(s.id_personal)) {
                personas.set(s.id_personal, {
                    id: s.id_personal,
                    nombre: `${s.nombre} ${s.apellido}`,
                    orden: `${s.apellido} ${s.nombre}`,
                    menu: s.tipo_menu,
                    celdas: {}, // { almuerzo: solicitud, cena: solicitud, ... }
                })
            }
            personas.get(s.id_personal).celdas[s.tipo_comida.toLowerCase()] = s
        }
        return [...porDia]
            .sort(([a], [b]) => a.localeCompare(b))
            .map(([fecha, personas]) => ({
                fecha,
                personas: [...personas.values()].sort((a, b) => a.orden.localeCompare(b.orden)),
            }))
    })

    /** Las 4 celdas de una persona, en el orden de las comidas: [{ comida, solicitud | undefined }] */
    function celdasDe(persona) {
        return COMIDAS.map((comida) => ({ comida, solicitud: persona.celdas[comida.id] }))
    }

    /** Al cargar: por revisar y editable → las regulares; si no, las que ya estaban autorizadas. */
    function marcarSegunEstado() {
        const lista =
            porRevisar.value && pedido.value.editable
                ? solicitudes.value.filter((s) => !esExcepcion(s))
                : solicitudes.value.filter((s) => s.estado.toLowerCase() === 'autorizado')
        marcadas.value = new Set(lista.map((s) => s.solicitud_id))
    }

    // atajos
    function soloRegulares() {
        marcadas.value = new Set(
            solicitudes.value.filter((s) => !esExcepcion(s)).map((s) => s.solicitud_id),
        )
    }
    function todo() {
        marcadas.value = new Set(solicitudes.value.map((s) => s.solicitud_id))
    }
    function nada() {
        marcadas.value = new Set()
    }

    function alternar(solicitud) {
        if (marcadas.value.has(solicitud.solicitud_id))
            marcadas.value.delete(solicitud.solicitud_id)
        else marcadas.value.add(solicitud.solicitud_id)
    }

    // lo que lee un lector de pantalla en cada celda: "Almuerzo de Camila Ortiz, excepción: autorizada"
    function etiqueta(comida, persona, solicitud) {
        const condicion = esExcepcion(solicitud) ? ', excepción' : ''
        const marca = marcadas.value.has(solicitud.solicitud_id) ? 'autorizada' : 'no autorizada'
        return `${comida.nombre} de ${persona.nombre}${condicion}: ${marca}`
    }

    async function cargar() {
        cargando.value = true
        errorCarga.value = ''
        try {
            pedido.value = await obtenerPedido(props.id)
            marcarSegunEstado()
        } catch (error) {
            errorCarga.value = error.status === 404 ? 'no-existe' : 'error'
        } finally {
            cargando.value = false
        }
    }

    // cerrar el diálogo con "Volver": el foco vuelve al botón "Autorizar"
    function cerrarConfirmacion() {
        confirmando.value = false
        botonAutorizar.value.focus()
    }

    // "Volver" en la ventanita de rechazo: el foco vuelve al botón "Rechazar"
    function cerrarRechazo() {
        rechazando.value = false
        botonRechazar.value.focus()
    }

    function alRechazar() {
        avisos.avisar(`Rechazaste el pedido de ${pedido.value.sector}`, 'exito')
        router.push({ name: 'autorizaciones', query: { fecha: fechaDelPedido.value } })
    }

    // 409 al rechazar: se cierra y se recarga, igual que al autorizar
    function alConflictoDeRechazo() {
        rechazando.value = false
        cargar()
    }

    // "Confirmar autorización" en el diálogo
    async function autorizar() {
        enviando.value = true
        try {
            await autorizarPedido(
                props.id,
                solicitudes.value.map((s) => ({
                    solicitud_id: s.solicitud_id,
                    autorizada: marcadas.value.has(s.solicitud_id),
                })),
                pedido.value.ultima_modificacion, // tal cual vino: si se pasa por new Date(), el PUT da 409
            )
            const cantidad = marcadas.value.size
            avisos.avisar(
                `Autorizaste ${cantidad} ${cantidad === 1 ? 'solicitud' : 'solicitudes'} de ${pedido.value.sector}`,
                'exito',
            )
            router.push({ name: 'autorizaciones', query: { fecha: fechaDelPedido.value } })
        } catch (error) {
            // se cierra el diálogo para que se vea el aviso que muestra el cliente.
            // 409: el pedido cambió, es de un día anterior, tiene entregas o lo rechazaron;
            // se recarga para mostrar cómo está ahora
            confirmando.value = false
            if (error.status === 409) cargar()
        } finally {
            enviando.value = false
        }
    }

    onMounted(cargar)
</script>

<template>
    <RouterLink class="volver" :to="{ name: 'autorizaciones', query: { fecha: fechaDelPedido } }">
        <IconoLinea nombre="flecha" :tamano="16" class="izquierda" /> Pedidos
    </RouterLink>

    <div
        v-if="cargando"
        class="tarjeta esqueletos"
        aria-busy="true"
        aria-label="Cargando el pedido"
    >
        <div v-for="n in 4" :key="n" class="esqueleto-fila">
            <span class="esqueleto esqueleto-nombre"></span>
            <span class="esqueleto esqueleto-dato"></span>
        </div>
    </div>

    <div v-else-if="errorCarga" class="tarjeta estado">
        <h2>
            {{ errorCarga === 'no-existe' ? 'El pedido no existe' : 'No se pudo cargar el pedido' }}
        </h2>
        <button
            v-if="errorCarga === 'error'"
            type="button"
            class="boton boton-secundario"
            @click="cargar"
        >
            Reintentar
        </button>
    </div>

    <template v-else>
        <EncabezadoPagina icono="autorizaciones" :titulo="titulo" :bajada="resumen">
            <template #acciones>
                <span class="pastilla" :class="estadoDe(pedido).clase">{{
                    estadoDe(pedido).texto
                }}</span>
            </template>
        </EncabezadoPagina>

        <p v-if="pedido.motivo_rechazo" class="aviso aviso-error">
            Rechazado: {{ pedido.motivo_rechazo }}
        </p>

        <section class="tarjeta hoja" aria-label="Solicitudes">
            <div v-if="pedido.editable" class="atajos" role="group" aria-label="Marcar">
                <button type="button" class="boton boton-secundario" @click="soloRegulares">
                    Solo regulares
                </button>
                <button type="button" class="boton boton-secundario" @click="todo">Todo</button>
                <button type="button" class="boton boton-secundario" @click="nada">Nada</button>
            </div>

            <div v-for="dia in dias" :key="dia.fecha" class="desplazable">
                <h2 v-if="dias.length > 1" class="titulo-dia">{{ fechaLarga(dia.fecha) }}</h2>
                <table class="grilla">
                    <thead>
                        <tr>
                            <th scope="col">Persona</th>
                            <th v-for="comida in COMIDAS" :key="comida.id" scope="col">
                                <span class="comida" :class="`comida-${comida.id}`">
                                    <IconoLinea :nombre="comida.icono" :tamano="16" />
                                    <span class="nombre-comida">{{ comida.nombre }}</span>
                                </span>
                            </th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-for="persona in dia.personas" :key="persona.id">
                            <th scope="row">
                                <b>{{ persona.nombre }}</b>
                                <small>{{ persona.menu }}</small>
                            </th>
                            <td v-for="{ comida, solicitud } in celdasDe(persona)" :key="comida.id">
                                <button
                                    v-if="solicitud"
                                    type="button"
                                    class="celda"
                                    :class="{ marcada: marcadas.has(solicitud.solicitud_id) }"
                                    :aria-pressed="marcadas.has(solicitud.solicitud_id)"
                                    :aria-label="etiqueta(comida, persona, solicitud)"
                                    :disabled="!pedido.editable"
                                    @click="alternar(solicitud)"
                                >
                                    <span aria-hidden="true">{{
                                        marcadas.has(solicitud.solicitud_id) ? '✓' : '✕'
                                    }}</span>
                                    <span
                                        v-if="esExcepcion(solicitud)"
                                        class="sello-e"
                                        aria-hidden="true"
                                        >E</span
                                    >
                                </button>
                                <span v-else class="sin-solicitud" aria-label="Sin pedido">—</span>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <p v-if="excepciones" class="referencia">
                <span class="sello-e" aria-hidden="true">E</span> Excepción, fuera del cupo
            </p>
        </section>

        <div v-if="pedido.editable" class="barra-accion">
            <span>
                <b class="numeros">{{ marcadas.size }}</b> de {{ solicitudes.length }} marcadas
            </span>
            <button
                v-if="porRevisar"
                ref="botonRechazar"
                type="button"
                class="boton boton-peligro"
                :disabled="enviando"
                @click="rechazando = true"
            >
                Rechazar
            </button>
            <button
                ref="botonAutorizar"
                type="button"
                class="boton boton-primario"
                :disabled="enviando || (porRevisar && marcadas.size === 0)"
                @click="confirmando = true"
            >
                Autorizar {{ marcadas.size }}
            </button>
        </div>

        <DialogoConfirmar
            v-if="confirmando"
            :titulo="titulo"
            :solicitudes="solicitudes"
            :marcadas="marcadas"
            :enviando="enviando"
            @volver="cerrarConfirmacion"
            @confirmar="autorizar"
        />

        <DialogoRechazo
            v-if="rechazando"
            :pedido-id="props.id"
            :titulo="titulo"
            @volver="cerrarRechazo"
            @rechazado="alRechazar"
            @conflicto="alConflictoDeRechazo"
        />
    </template>
</template>

<style scoped>
/* Pantalla 13 (GUIA-CSS 9.2 "Revisar un pedido" y 8.16 "Barras de acción"). */

.volver {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    margin-bottom: 8px;
    font-weight: 600;
    color: var(--datos);
    text-decoration: none;
}

.izquierda {
    transform: rotate(90deg);
}

.aviso {
    margin: 0 0 16px;
}

.hoja {
    overflow: hidden;
}

.atajos {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    padding: 14px 22px;
    border-bottom: 1px solid var(--borde);
}

.desplazable {
    overflow-x: auto; /* en pantallas angostas la grilla se desplaza adentro de la tarjeta */
}

.titulo-dia {
    margin: 0;
    padding: 16px 22px 0;
    font-size: 16px;
}

.titulo-dia::first-letter {
    text-transform: uppercase;
}

/* ---------- grilla: persona por comida ---------- */

.grilla {
    width: 100%;
    min-width: 520px;
    border-collapse: separate;
    border-spacing: 0;
}

.grilla th,
.grilla td {
    padding: 8px 10px;
    text-align: center;
    border-bottom: 1px solid var(--borde);
}

.grilla thead th {
    padding-top: 14px;
    font-size: 14px;
    font-weight: 650;
}

.grilla th:first-child {
    padding-left: 22px;
    text-align: left;
}

.grilla tbody tr:last-child > * {
    border-bottom: 0;
}

.grilla tbody th b {
    display: block;
    font-weight: 650;
}

.grilla tbody th small {
    font-size: 13px;
    font-weight: 400;
    color: var(--texto-suave);
}

.comida {
    display: inline-flex;
    align-items: center;
    gap: 6px;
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

/* celda: ✕ con borde punteado (no se autoriza) o ✓ en verde (se autoriza); la E es excepción */
.celda {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    min-width: 64px;
    min-height: 44px;
    font: inherit;
    font-size: 17px;
    font-weight: 700;
    color: var(--rechazado);
    background: none;
    border: 1.5px dashed var(--borde);
    border-radius: 12px;
    cursor: pointer;
}

.celda.marcada {
    color: var(--autorizado);
    background: var(--autorizado-fondo);
    border: 1.5px solid color-mix(in srgb, var(--autorizado-solido) 55%, transparent);
}

.celda:disabled {
    cursor: default;
    opacity: 0.75;
}

.sello-e {
    padding: 0 6px;
    font-size: 11.5px;
    font-weight: 700;
    line-height: 20px;
    color: var(--excepcion);
    background: var(--excepcion-fondo);
    border-radius: 5px;
}

.sin-solicitud {
    color: var(--texto-suave);
}

.referencia {
    display: flex;
    align-items: center;
    gap: 8px;
    margin: 0;
    padding: 12px 22px;
    font-size: 13px;
    color: var(--texto-suave);
    border-top: 1px solid var(--borde);
}

/* ---------- barra de acción, fija abajo ---------- */

.barra-accion {
    position: sticky;
    bottom: 0;
    z-index: 5;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
    margin-top: 18px;
    padding: 14px 22px;
    background: color-mix(in srgb, var(--superficie) 92%, transparent);
    backdrop-filter: blur(12px);
    border-top: 1px solid var(--borde);
    border-radius: var(--radio-chico);
}

.barra-accion > span {
    margin-right: auto;
}

/* ---------- carga y error (guía 8.14), como en la lista ---------- */

.esqueleto-fila {
    display: flex;
    justify-content: space-between;
    gap: 16px;
    padding: 20px 22px;
    border-bottom: 1px solid var(--borde);
}

.esqueleto {
    display: block;
    height: 14px;
    border-radius: 8px;
    background: var(--hundido);
}

.esqueleto-nombre {
    width: 40%;
}

.esqueleto-dato {
    width: 30%;
}

.estado {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    padding: 48px 24px;
    text-align: center;
}

.estado h2 {
    margin: 0;
    font-size: 1.06rem;
}

/* ---------- celular y tablet ---------- */

/* debajo de 1024 px el portal tiene la barra de secciones abajo: la barra de acción va encima */
@media (max-width: 1023px) {
    .barra-accion {
        bottom: calc(64px + env(safe-area-inset-bottom));
    }
}

@media (max-width: 767px) {
    .atajos,
    .referencia,
    .barra-accion {
        padding: 12px 16px;
    }

    .barra-accion > span {
        width: 100%;
    }

    .barra-accion .boton {
        flex: 1;
    }

    .grilla {
        min-width: 0;
    }

    .grilla th:first-child {
        padding-left: 16px;
    }

    /* en el celular la columna se reconoce por el ícono; el nombre queda solo para el lector de pantalla */
    .nombre-comida {
        position: absolute;
        width: 1px;
        height: 1px;
        overflow: hidden;
        clip-path: inset(50%);
        white-space: nowrap;
    }

    .celda {
        min-width: 48px;
    }
}
</style>
