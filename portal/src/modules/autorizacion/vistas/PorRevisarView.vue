<script setup>
    import { computed, onMounted, ref, watch } from 'vue'
    import { useRoute, useRouter } from 'vue-router'
    import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import TiraDias from '../componentes/TiraDias.vue'
    import ListaDelDia from '../componentes/ListaDelDia.vue'
    import MatrizSemana from '../componentes/MatrizSemana.vue'
    import {
        exportarPersonasAutorizadas,
        exportarTotalesPorSector,
        listarFechasConPedidos,
        listarPedidos,
        listarTodosLosPedidos,
    } from '../servicio'
    import { listarMenus, listarSectores, listarTiposComida } from '@/api/catalogos'
    import { useAvisosStore } from '@/stores/avisos'
    import { esExcepcion } from '../estados'
    import {
        fechaConPedidos,
        fechaLarga,
        finDeSemana,
        formatoCorto,
        hoy,
        inicioDeSemana,
        rangoDeFechas,
        sumarDias,
    } from '@/utils/fechas'

    const ESTADOS = [
        { valor: '', nombre: 'Todos los estados' },
        { valor: 'confirmado', nombre: 'Por revisar' },
        { valor: 'autorizado', nombre: 'Autorizados' },
        { valor: 'rechazado', nombre: 'Rechazados' },
    ]

    const CONDICIONES = [
        { valor: '', nombre: 'Todas las condiciones' },
        { valor: 'regular', nombre: 'Con regulares' },
        { valor: 'excepcion', nombre: 'Con excepciones' },
    ]

    const SIN_FILTROS = { sector: '', tipo_comida: '', tipo_menu: '', condicion: '', estado: '' }

    const ORDEN_ESTADO = { confirmado: 0, autorizado: 1, rechazado: 2 }

    const route = useRoute()
    const router = useRouter()

    const fechaInicial = /^\d{4}-\d{2}-\d{2}$/.test(route.query.fecha) ? route.query.fecha : hoy()
    const avisos = useAvisosStore()

    const fecha = ref(fechaInicial)
    const modo = ref('dia')
    const inicioTira = ref(inicioDeSemana(fechaInicial))
    const conteos = ref({})
    const filtros = ref({ ...SIN_FILTROS })

    const sectores = ref([])
    const comidas = ref([])
    const menus = ref([])

    const hayFiltros = computed(() => Object.values(filtros.value).some((valor) => valor !== ''))

    const filtrosDeLaTira = computed(() => ({
        sector: filtros.value.sector,
        estado: filtros.value.estado,
    }))

    const textoSemana = computed(
        () =>
            `Semana del ${formatoCorto(inicioDeSemana(fecha.value))} al ${formatoCorto(finDeSemana(fecha.value))}`,
    )

    const diasDeLaSemana = computed(() =>
        rangoDeFechas(inicioDeSemana(fecha.value), finDeSemana(fecha.value)),
    )

    const tituloHoja = computed(() =>
        modo.value === 'semana' ? textoSemana.value : `Pedidos del ${fechaLarga(fecha.value)}`,
    )

    const textoVacio = computed(() => {
        const cuando =
            modo.value === 'semana'
                ? `en la ${textoSemana.value.toLowerCase()}`
                : `el ${fechaLarga(fecha.value)}`
        return `No hay pedidos ${cuando}${hayFiltros.value ? ' con estos filtros' : ''}`
    })

    const pedidos = ref([])
    const pedidosDelDia = ref([])
    const pagina = ref(1)
    const totalPaginas = ref(1)
    const cargando = ref(true)
    const errorCarga = ref(false)

    const coincide = computed(() => {
        const { tipo_comida, tipo_menu, condicion } = filtros.value
        const nombre = (lista, id) =>
            lista.find((item) => item.id === id)?.nombre.trim().toLowerCase()
        const comida = nombre(comidas.value, tipo_comida)
        const menu = nombre(menus.value, tipo_menu)
        return (s) =>
            (!comida || s.tipo_comida.trim().toLowerCase() === comida) &&
            (!menu || s.tipo_menu.trim().toLowerCase() === menu) &&
            (!condicion ||
                (condicion === 'excepcion'
                    ? esExcepcion(s)
                    : s.tipo_solicitud.trim().toLowerCase() === 'regular'))
    })

    function soloLoFiltrado(lista) {
        return lista.map((pedido) => ({
            ...pedido,
            solicitudes: pedido.solicitudes.filter(coincide.value),
        }))
    }

    const visibles = computed(() => soloLoFiltrado(pedidos.value))
    const visiblesDelDia = computed(() => soloLoFiltrado(pedidosDelDia.value))

    const pedidosOrdenados = computed(() =>
        [...visibles.value].sort(
            (a, b) =>
                ORDEN_ESTADO[a.estado.toLowerCase()] - ORDEN_ESTADO[b.estado.toLowerCase()] ||
                a.sector.localeCompare(b.sector),
        ),
    )
    const porRevisar = computed(
        () => pedidos.value.filter((p) => p.estado.toLowerCase() === 'confirmado').length,
    )

    async function cargarConteos() {
        try {
            const lista = await listarFechasConPedidos({
                fecha_inicio: inicioTira.value,
                fecha_fin: sumarDias(inicioTira.value, 13),
                ...filtrosDeLaTira.value,
            })
            conteos.value = Object.fromEntries(lista.map((dia) => [dia.fecha, dia]))
        } catch {
            // el aviso ya lo muestra el cliente
        }
    }

    async function cargarPedidos() {
        cargando.value = true
        errorCarga.value = false
        try {
            if (modo.value === 'semana') {
                pedidos.value = await listarTodosLosPedidos({
                    fecha_inicio: inicioDeSemana(fecha.value),
                    fecha_fin: finDeSemana(fecha.value),
                    ...filtros.value,
                })
                return
            }
            const consulta = { fecha_inicio: fecha.value, fecha_fin: fecha.value, ...filtros.value }
            const respuesta = await listarPedidos({ ...consulta, pagina: pagina.value })
            totalPaginas.value = Math.max(respuesta.total_paginas, 1)
            pedidosDelDia.value =
                totalPaginas.value > 1 ? await listarTodosLosPedidos(consulta) : respuesta.pedidos
            pedidos.value = respuesta.pedidos
        } catch {
            // el aviso ya lo muestra el cliente; acá queda el botón para reintentar
            errorCarga.value = true
        } finally {
            cargando.value = false
        }
    }

    function irAPagina(numero) {
        pagina.value = numero
        cargarPedidos()
    }

    function elegirDelInput(evento) {
        if (evento.target.value) fecha.value = evento.target.value
        else evento.target.value = fecha.value
    }

    async function saltar(direccion) {
        const desde =
            modo.value === 'dia'
                ? fecha.value
                : direccion > 0
                  ? finDeSemana(fecha.value)
                  : inicioDeSemana(fecha.value)
        const rango =
            direccion > 0
                ? { fecha_inicio: sumarDias(desde, 1), fecha_fin: sumarDias(desde, 90) }
                : { fecha_inicio: sumarDias(desde, -90), fecha_fin: sumarDias(desde, -1) }
        try {
            const lista = await listarFechasConPedidos({ ...rango, ...filtrosDeLaTira.value })
            const destino = fechaConPedidos(lista, desde, direccion)
            if (destino) fecha.value = destino
            else
                avisos.avisar(
                    direccion > 0 ? 'No hay pedidos más adelante' : 'No hay pedidos más atrás',
                )
        } catch {
            // el aviso ya lo muestra el cliente
        }
    }

    function abrir(pedido) {
        router.push({ name: 'autorizacion-detalle', params: { id: pedido.pedido_id } })
    }

    const menuExportar = ref(null)
    const exportando = ref(false)

    async function exportar(descargar, filtrosDelCsv) {
        menuExportar.value.open = false
        exportando.value = true
        const rango =
            modo.value === 'semana'
                ? { fecha_desde: inicioDeSemana(fecha.value), fecha_hasta: finDeSemana(fecha.value) }
                : { fecha_desde: fecha.value, fecha_hasta: fecha.value }
        await descargar({ ...rango, ...filtrosDelCsv }).catch(() => {})
        exportando.value = false
    }

    function exportarPersonas() {
        const { sector, tipo_comida } = filtros.value
        return exportar(exportarPersonasAutorizadas, { sector, tipo_comida })
    }

    function exportarTotales() {
        const { sector, tipo_comida, tipo_menu, condicion } = filtros.value
        return exportar(exportarTotalesPorSector, { sector, tipo_comida, tipo_menu, condicion })
    }

    function limpiarFiltros() {
        filtros.value = { ...SIN_FILTROS }
    }

    async function cargarOpciones() {
        const [listaSectores, listaComidas, listaMenus] = await Promise.all(
            [listarSectores(), listarTiposComida(), listarMenus()].map((consulta) =>
                consulta.catch(() => []),
            ),
        )
        sectores.value = listaSectores
        comidas.value = listaComidas
        menus.value = listaMenus
    }

    // cambia el día: si queda fuera de la tira, la tira pasa a esa semana; y se piden sus pedidos
    watch(fecha, (nueva) => {
        if (nueva < inicioTira.value || nueva > sumarDias(inicioTira.value, 13)) {
            inicioTira.value = inicioDeSemana(nueva)
        }
        pagina.value = 1
        cargarPedidos()
    })

    watch(inicioTira, cargarConteos)
    watch(modo, cargarPedidos)

    watch(
        filtros,
        () => {
            cargarConteos()
            pagina.value = 1
            cargarPedidos()
        },
        { deep: true },
    )

    onMounted(() => {
        cargarOpciones()
        cargarConteos()
        cargarPedidos()
    })
</script>

<template>
    <EncabezadoPagina icono="autorizaciones" titulo="Pedidos">
        <template #acciones>
            <details ref="menuExportar" class="exportar">
                <summary class="boton boton-secundario">
                    <IconoLinea nombre="descargar" :tamano="17" />
                    {{ exportando ? 'Exportando…' : 'Exportar CSV' }}
                </summary>
                <div class="opciones-exportar tarjeta">
                    <button type="button" :disabled="exportando" @click="exportarPersonas">
                        Personas autorizadas
                    </button>
                    <button type="button" :disabled="exportando" @click="exportarTotales">
                        Totales por sector
                    </button>
                </div>
            </details>
        </template>
    </EncabezadoPagina>

    <section class="tarjeta barra-fechas" aria-label="Fecha">
        <div class="navegacion">
            <div class="segmentado" role="group" aria-label="Vista">
                <button type="button" :aria-pressed="modo === 'dia'" @click="modo = 'dia'">
                    <IconoLinea nombre="pedidos" :tamano="17" /> Día
                </button>
                <button type="button" :aria-pressed="modo === 'semana'" @click="modo = 'semana'">
                    <IconoLinea nombre="calendario" :tamano="17" /> Semana
                </button>
            </div>

            <div class="fecha">
                <button
                    type="button"
                    class="boton boton-secundario boton-icono"
                    :aria-label="
                        modo === 'dia' ? 'Día anterior con pedidos' : 'Semana anterior con pedidos'
                    "
                    @click="saltar(-1)"
                >
                    <IconoLinea nombre="flecha" class="izquierda" />
                </button>

                <div class="control">
                    <input
                        type="date"
                        :value="fecha"
                        aria-label="Elegir día"
                        @change="elegirDelInput"
                    />
                </div>

                <button
                    type="button"
                    class="boton boton-secundario boton-icono"
                    :aria-label="
                        modo === 'dia'
                            ? 'Día siguiente con pedidos'
                            : 'Semana siguiente con pedidos'
                    "
                    @click="saltar(1)"
                >
                    <IconoLinea nombre="flecha" class="derecha" />
                </button>
            </div>
        </div>

        <div class="filtros" role="group" aria-label="Filtros">
            <div class="control">
                <select v-model="filtros.sector" aria-label="Sector">
                    <option value="">Todos los sectores</option>
                    <option v-for="s in sectores" :key="s.id" :value="s.id">{{ s.nombre }}</option>
                </select>
            </div>
            <div class="control">
                <select v-model="filtros.tipo_comida" aria-label="Comida">
                    <option value="">Todas las comidas</option>
                    <option v-for="c in comidas" :key="c.id" :value="c.id">{{ c.nombre }}</option>
                </select>
            </div>
            <div class="control">
                <select v-model="filtros.tipo_menu" aria-label="Menú">
                    <option value="">Todos los menús</option>
                    <option v-for="m in menus" :key="m.id" :value="m.id">{{ m.nombre }}</option>
                </select>
            </div>
            <div class="control">
                <select v-model="filtros.condicion" aria-label="Condición">
                    <option v-for="c in CONDICIONES" :key="c.valor" :value="c.valor">
                        {{ c.nombre }}
                    </option>
                </select>
            </div>
            <div class="control">
                <select v-model="filtros.estado" aria-label="Estado">
                    <option v-for="e in ESTADOS" :key="e.valor" :value="e.valor">
                        {{ e.nombre }}
                    </option>
                </select>
            </div>
            <button
                v-if="hayFiltros"
                type="button"
                class="boton boton-secundario"
                @click="limpiarFiltros"
            >
                Limpiar
            </button>
        </div>

        <TiraDias
            :desde="inicioTira"
            :conteos="conteos"
            :seleccionada="fecha"
            :modo="modo"
            @seleccionar="fecha = $event"
        />
    </section>

    <section class="tarjeta hoja" :aria-label="tituloHoja">
        <header class="hoja-encabezado">
            <h2>{{ tituloHoja }}</h2>
            <span v-if="!cargando && porRevisar" class="pastilla pastilla-revisar"
                >{{ porRevisar }} por revisar</span
            >
        </header>

        <div v-if="cargando" class="esqueletos" aria-busy="true" aria-label="Cargando pedidos">
            <div v-for="n in 3" :key="n" class="esqueleto-fila">
                <span class="esqueleto esqueleto-nombre"></span>
                <span class="esqueleto esqueleto-dato"></span>
            </div>
        </div>

        <div v-else-if="errorCarga" class="estado">
            <h2>No se pudieron cargar los pedidos</h2>
            <button type="button" class="boton boton-secundario" @click="cargarPedidos">
                Reintentar
            </button>
        </div>

        <div v-else-if="pedidos.length === 0" class="estado">
            <span class="estado-icono"><IconoLinea nombre="pedidos" :tamano="32" /></span>
            <h2>{{ textoVacio }}</h2>
        </div>

        <MatrizSemana
            v-else-if="modo === 'semana'"
            :pedidos="visibles"
            :dias="diasDeLaSemana"
            :conteos="conteos"
            :seleccionada="fecha"
            @abrir="abrir"
        />

        <template v-else>
            <ListaDelDia :pedidos="pedidosOrdenados" :del-dia="visiblesDelDia" @abrir="abrir" />

            <nav v-if="totalPaginas > 1" class="paginador" aria-label="Páginas">
                <button
                    type="button"
                    class="boton boton-secundario"
                    :disabled="pagina <= 1"
                    @click="irAPagina(pagina - 1)"
                >
                    Anterior
                </button>
                <span class="numeros">Página {{ pagina }} de {{ totalPaginas }}</span>
                <button
                    type="button"
                    class="boton boton-secundario"
                    :disabled="pagina >= totalPaginas"
                    @click="irAPagina(pagina + 1)"
                >
                    Siguiente
                </button>
            </nav>
        </template>
    </section>
</template>

<style scoped>
.exportar {
    position: relative;
}

.exportar summary {
    list-style: none;
    cursor: pointer;
}

.exportar summary::-webkit-details-marker {
    display: none;
}

.opciones-exportar {
    position: absolute;
    top: calc(100% + 6px);
    right: 0;
    z-index: 10;
    display: flex;
    flex-direction: column;
    min-width: 220px;
    padding: 6px;
}

.opciones-exportar button {
    padding: 10px 12px;
    font: inherit;
    text-align: left;
    color: var(--texto);
    background: none;
    border: 0;
    border-radius: 8px;
    cursor: pointer;
}

.opciones-exportar button:hover,
.opciones-exportar button:focus-visible {
    background: var(--hundido);
}

.barra-fechas {
    display: flex;
    flex-direction: column;
    gap: 14px;
    padding: 18px 22px 22px;
}

.navegacion {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px 14px;
}

.fecha {
    display: flex;
    align-items: center;
    gap: 8px;
}

.fecha .control input {
    font-variant-numeric: tabular-nums;
}

.filtros {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
    gap: 10px;
}

.izquierda {
    transform: rotate(90deg);
}

.derecha {
    transform: rotate(-90deg);
}

.hoja {
    margin-top: 26px;
    overflow: hidden;
}

.hoja-encabezado {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px 12px;
    padding: 18px 22px 14px;
}

.hoja-encabezado h2 {
    margin: 0;
    font-size: 17px;
}

.hoja-encabezado h2::first-letter {
    text-transform: uppercase;
}

.paginador {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    padding: 14px 22px;
    border-top: 1px solid var(--borde);
}

.esqueleto-fila {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 20px 22px;
    border-top: 1px solid var(--borde);
}

.esqueleto {
    display: block;
    height: 14px;
    border-radius: 8px;
    background: linear-gradient(
        90deg,
        var(--hundido),
        color-mix(in srgb, var(--hundido) 40%, var(--superficie)),
        var(--hundido)
    );
    background-size: 300% 100%;
    animation: brillo 1.3s ease-in-out infinite;
}

.esqueleto-nombre {
    width: 40%;
}

.esqueleto-dato {
    width: 20%;
}

@keyframes brillo {
    from {
        background-position: 100% 0;
    }
    to {
        background-position: 0 0;
    }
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

.estado p {
    max-width: 46ch;
    margin: 0;
    color: var(--texto-suave);
}

.estado-icono {
    display: grid;
    place-items: center;
    width: 76px;
    height: 76px;
    color: var(--datos);
    background: var(--celeste-fondo);
    border-radius: 50%;
}

@media (max-width: 767px) {
    .exportar,
    .exportar summary {
        width: 100%;
    }

    .opciones-exportar {
        left: 0;
    }

    .barra-fechas {
        padding: 14px 16px 18px;
    }

    .fecha {
        width: 100%;
    }

    .fecha .control {
        flex: 1;
        min-width: 0;
    }

    .filtros {
        grid-template-columns: minmax(0, 1fr);
    }

    .hoja-encabezado {
        padding: 14px 16px 10px;
    }
}

@media (prefers-reduced-motion: reduce) {
    .esqueleto {
        animation: none;
    }
}
</style>
