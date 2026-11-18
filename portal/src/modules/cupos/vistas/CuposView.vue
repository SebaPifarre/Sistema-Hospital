<script setup>
    import { onMounted, ref } from 'vue'
    import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import { useAvisosStore } from '@/stores/avisos'
    import { validarCuposDelSector } from '../validaciones'
    import { listarCuposPorSector, crearCupo, modificarCupo } from '../servicio'

    const avisos = useAvisosStore()

    // ícono y color de cada comida (guía, sección 2: un color por comida); la cena usa la luna
    const ICONO_COMIDA = { Desayuno: 'desayuno', Almuerzo: 'almuerzo', Merienda: 'merienda', Cena: 'luna' }
    const CUPO_MAXIMO = 9999

    const sectores = ref([])

    const cargando = ref(true)
    const errorCarga = ref(false)
    const guardando = ref(false)

    const editando = ref(null)  // Aca iria el id del sector que estoy editando
    const valores = ref({})     // lo escrito en cada input: { id_tipo_comida: cantidad }
    const errores = ref({})     // el error de cada input: { id_tipo_comida: 'mensaje' }

    async function cargarPagina() {
        cargando.value = true
        errorCarga.value = false
        try {
            const respuesta = await listarCuposPorSector()
            sectores.value = respuesta.data
        }
        catch {
            // el aviso ya lo muestra el cliente; acá solo se deja el botón para reintentar
            errorCarga.value = true
        }
        finally {
            cargando.value = false
        }
    }

    function empezarEdicion(sector) {
        editando.value = sector.id_sector
        errores.value = {}
        valores.value = {}
        for (const cupo of sector.cupos) {
            valores.value[cupo.id_tipo_comida] = cupo.cantidad ?? ''
        }
    }

    function salirEdicion() {
        editando.value = null
    }

    // los botones − / + del contador: bajar de 1 deja el campo vacío (sin cupo)
    function sumar(idComida) {
        const actual = Number(valores.value[idComida]) || 0
        valores.value[idComida] = Math.min(actual + 1, CUPO_MAXIMO)
    }

    function restar(idComida) {
        const actual = Number(valores.value[idComida]) || 0
        valores.value[idComida] = actual > 1 ? actual - 1 : ''
    }

    async function actualizarYCrear(sector) {
        for (const cupo of sector.cupos) {
            const valor = valores.value[cupo.id_tipo_comida]
            if (valor === '' || Number(valor) === cupo.cantidad) continue   // vacío o sin cambios

            const datos = { id_sector: sector.id_sector, id_tipo_comida: cupo.id_tipo_comida, cantidad: Number(valor) }
            if (cupo.id_cupo === null) await crearCupo(datos)
            else await modificarCupo(cupo.id_cupo, datos)
        }
    }

    async function guardarSectorModificado(sector) {
        errores.value = validarCuposDelSector(sector, valores.value)
        if (Object.keys(errores.value).length > 0) return

        guardando.value = true
        try {
            await actualizarYCrear(sector)
            avisos.avisar(`Cupos de ${sector.sector} guardados`, 'exito')
            salirEdicion()
            await cargarPagina()
        }
        catch (e) {
            // el aviso lo muestra el cliente; si otro lo cambió a la vez (409) se recargan los datos
            if (e.status === 409) {
                salirEdicion()
                await cargarPagina()
            }
        }
        finally {
            guardando.value = false
        }
    }

    onMounted(cargarPagina)
</script>

<template>
    <EncabezadoPagina
        icono="cupos"
        titulo="Cupos por sector"
        bajada="Cuántas personas por día entran como regulares en cada comida. El resto llega como excepción. Los cambios rigen para los pedidos nuevos."
    />

    <section class="tarjeta hoja" aria-label="Cupos por sector">
        <!-- cargando: filas grises con la forma de la tabla, nunca la pantalla en blanco (guía 8.14) -->
        <div v-if="cargando" class="esqueletos" aria-busy="true" aria-label="Cargando cupos">
            <div v-for="n in 4" :key="n" class="esqueleto-fila">
                <span class="esqueleto esqueleto-nombre"></span>
                <span class="esqueleto esqueleto-dato"></span>
            </div>
        </div>

        <div v-else-if="errorCarga" class="estado">
            <h2>No se pudieron cargar los cupos</h2>
            <p>Revisá la conexión y volvé a intentarlo.</p>
            <button type="button" class="boton boton-secundario" @click="cargarPagina">Reintentar</button>
        </div>

        <div v-else-if="sectores.length === 0" class="estado">
            <span class="estado-icono"><IconoLinea nombre="cupos" :tamano="32" /></span>
            <h2>Todavía no hay sectores activos</h2>
            <p>Cuando se cree un sector desde la aplicación privada, vas a poder cargarle los cupos acá.</p>
        </div>

        <!-- en pantallas anchas es una tabla; en el celular cada fila es una tarjeta -->
        <div v-else class="desplazable">
            <table class="tabla-cupos">
                <thead>
                    <tr>
                        <th scope="col">Sector</th>
                        <th scope="col" v-for="cupo in sectores[0]?.cupos" :key="cupo.id_tipo_comida" class="col-comida">
                            <span class="comida" :class="`comida-${ICONO_COMIDA[cupo.comida] ?? 'otra'}`">
                                <IconoLinea v-if="ICONO_COMIDA[cupo.comida]" :nombre="ICONO_COMIDA[cupo.comida]" :tamano="16" />
                                {{ cupo.comida }}
                            </span>
                        </th>
                        <th scope="col" class="col-acciones"><span class="oculto">Acciones</span></th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="sector in sectores" :key="sector.id_sector"
                        :class="{ 'fila-editando': editando === sector.id_sector }">
                        <th scope="row" class="nombre-sector">{{ sector.sector }}</th>

                        <td v-for="cupo in sector.cupos" :key="cupo.id_tipo_comida" class="celda-cupo">
                            <!-- en el celular no hay encabezado: cada celda dice de qué comida es -->
                            <span class="etiqueta-celular comida" :class="`comida-${ICONO_COMIDA[cupo.comida] ?? 'otra'}`">
                                <IconoLinea v-if="ICONO_COMIDA[cupo.comida]" :nombre="ICONO_COMIDA[cupo.comida]" :tamano="15" />
                                {{ cupo.comida }}
                            </span>

                            <template v-if="editando === sector.id_sector">
                                <div class="contador" :class="{ invalido: errores[cupo.id_tipo_comida] }">
                                    <button type="button" class="contador-boton" :disabled="guardando"
                                            :aria-label="`Restar uno a ${cupo.comida} de ${sector.sector}`"
                                            @click="restar(cupo.id_tipo_comida)">−</button>
                                    <input
                                        type="number" inputmode="numeric" min="1" :max="CUPO_MAXIMO"
                                        class="contador-valor"
                                        v-model="valores[cupo.id_tipo_comida]"
                                        :disabled="guardando"
                                        :aria-label="`${cupo.comida} de ${sector.sector}`"
                                        :aria-invalid="errores[cupo.id_tipo_comida] ? 'true' : null"
                                        :aria-describedby="errores[cupo.id_tipo_comida] ? `error-${cupo.id_tipo_comida}` : null"
                                    />
                                    <button type="button" class="contador-boton" :disabled="guardando"
                                            :aria-label="`Sumar uno a ${cupo.comida} de ${sector.sector}`"
                                            @click="sumar(cupo.id_tipo_comida)">+</button>
                                </div>
                                <p v-if="errores[cupo.id_tipo_comida]" :id="`error-${cupo.id_tipo_comida}`" class="error-campo">
                                    {{ errores[cupo.id_tipo_comida] }}
                                </p>
                            </template>
                            <span v-else-if="cupo.cantidad !== null" class="cantidad numeros">{{ cupo.cantidad }}</span>
                            <span v-else class="sin-cupo">Sin cupo</span>
                        </td>

                        <td class="celda-acciones">
                            <div v-if="editando === sector.id_sector" class="acciones">
                                <button type="button" class="boton boton-fantasma" :disabled="guardando" @click="salirEdicion">Cancelar</button>
                                <button type="button" class="boton boton-primario" :disabled="guardando" @click="guardarSectorModificado(sector)">
                                    <span v-if="guardando" class="girando" aria-hidden="true"></span>
                                    {{ guardando ? 'Guardando' : 'Guardar' }}
                                </button>
                            </div>
                            <!-- el aria-label dice qué sector se modifica: el lector de pantalla no lee solo "Modificar" -->
                            <button v-else type="button" class="boton boton-secundario boton-chico" :disabled="editando !== null"
                                    :aria-label="`Modificar ${sector.sector}`" @click="empezarEdicion(sector)">
                                Modificar
                            </button>
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>
    </section>
</template>

<style scoped>
/*
 * Cupos por sector (maqueta v3, página 37; GUIA-CSS.md 8.9, 8.14, 8.17 y 9.2).
 *
 * Mobile first: de base cada sector es una tarjeta con sus comidas en dos columnas (cuatro
 * desde 560 px). Desde 1024 px es la tabla con encabezado marino y filas de 64 px. La guía pasa
 * las tablas a tarjetas recién a 767 px, pero acá la fila en edición (cuatro contadores − / +
 * más Cancelar y Guardar) necesita ~930 px: entre 768 y 1023 px Guardar quedaba fuera de la vista.
 *
 * Los tokens que la guía define y base.css todavía no tiene (--encabezado-tabla, --hundido,
 * --borde-fuerte, --celeste-fondo) se usan con un valor de respaldo: cuando se agreguen a
 * base.css, esta pantalla los toma sola.
 */

.hoja {
    --th-fondo: var(--encabezado-tabla, var(--marino));
    --linea: var(--borde);
    --linea-fuerte: var(--borde-fuerte, var(--borde));
    --hundido-local: var(--hundido, var(--superficie-suave));
    --resaltado: var(--celeste-fondo, var(--revisar-fondo));

    overflow: hidden;
    border: 1px solid color-mix(in srgb, var(--borde) 60%, transparent);
}

/* ---------- comidas: ícono de su color y nombre ---------- */

.comida {
    display: inline-flex;
    align-items: center;
    gap: 6px;
}

.comida :deep(svg) {
    flex: none;
}

.comida-desayuno :deep(svg) { color: var(--desayuno); }
.comida-almuerzo :deep(svg) { color: var(--almuerzo); }
.comida-merienda :deep(svg) { color: var(--merienda); }
.comida-luna :deep(svg) { color: var(--cena); }

/* ---------- tabla: base celular (cada fila es una tarjeta) ---------- */

.tabla-cupos,
.tabla-cupos tbody {
    display: block;
    width: 100%;
}

.tabla-cupos thead {
    display: none;
}

.tabla-cupos tr {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    padding: 16px;
    border-bottom: 1px solid var(--linea);
}

.tabla-cupos tr:last-child {
    border-bottom: 0;
}

.nombre-sector {
    grid-column: 1 / -1;
    font-size: 1.05rem;
    font-weight: 700;
    font-stretch: 110%;
    text-align: left;
}

.celda-cupo {
    display: flex;
    flex-direction: column;
    gap: 6px;
    min-width: 0;
}

.etiqueta-celular {
    font-size: 0.84rem;
    font-weight: 620;
    color: var(--texto-suave);
}

.celda-acciones {
    grid-column: 1 / -1;
}

.celda-acciones > .boton,
.acciones .boton {
    width: 100%;
}

.acciones {
    display: flex;
    gap: 8px;
}

.acciones .boton {
    flex: 1;
}

.fila-editando {
    background: color-mix(in srgb, var(--resaltado) 60%, var(--superficie));
}

/* ---------- valores ---------- */

.cantidad {
    font-size: 1.05rem;
    font-weight: 700;
}

.sin-cupo {
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--texto-tenue);
}

/* ---------- contador − / + (guía 8.17) ---------- */

.contador {
    display: inline-flex;
    align-items: stretch;
    width: fit-content;
    overflow: hidden;
    background: var(--superficie);
    border: 1.5px solid var(--linea-fuerte);
    border-radius: 10px;
    transition: border-color 0.15s, box-shadow 0.15s;
}

.contador:focus-within {
    border-color: var(--datos);
    box-shadow: var(--foco);
}

.contador.invalido {
    border-color: var(--rechazado);
}

.contador-boton {
    width: 40px;
    min-height: 44px;   /* área táctil mínima del portal */
    padding: 0;
    font: inherit;
    font-size: 1.1rem;
    font-weight: 600;
    color: var(--texto-suave);
    background: var(--superficie-suave);
    border: 0;
    cursor: pointer;
    transition: background-color 0.15s, color 0.15s;
}

.contador-boton:hover:not(:disabled) {
    color: var(--texto);
    background: var(--hundido-local);
}

.contador-boton:focus-visible {
    outline: 2px solid var(--datos);
    outline-offset: -2px;
}

.contador-boton:disabled {
    opacity: 0.45;
    cursor: default;
}

.contador-valor {
    width: 52px;
    padding: 0;
    font: inherit;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
    text-align: center;
    color: var(--texto);
    background: transparent;
    border: 0;
    border-inline: 1px solid var(--linea);
    outline: none;
    appearance: textfield;
    -moz-appearance: textfield;
}

/* sin las flechitas del navegador: para eso están − y + */
.contador-valor::-webkit-outer-spin-button,
.contador-valor::-webkit-inner-spin-button {
    margin: 0;
    -webkit-appearance: none;
}

.celda-cupo .error-campo {
    font-size: 0.8rem;
    line-height: 1.3;
}

/* ---------- botones propios de la pantalla ---------- */

.boton-chico {
    min-height: 36px;
    padding: 6px 14px;
    font-size: 0.9rem;
    border-radius: 9px;
}

.boton-fantasma {
    color: var(--texto-suave);
    background: transparent;
}

.boton-fantasma:hover:not(:disabled) {
    color: var(--texto);
    background: var(--hundido-local);
}

.boton:active:not(:disabled) {
    transform: scale(0.97);
}

/* mientras guarda: botón deshabilitado con su spinner, así no hay envíos dobles (guía 8.1) */
.girando {
    width: 16px;
    height: 16px;
    border: 2.5px solid currentColor;
    border-right-color: transparent;
    border-radius: 50%;
    animation: girar 0.7s linear infinite;
}

@keyframes girar {
    to { transform: rotate(360deg); }
}

.oculto {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
}

/* ---------- carga, vacío y error (guía 8.14) ---------- */

.esqueleto-fila {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 20px 22px;
    border-bottom: 1px solid var(--linea);
}

.esqueleto-fila:last-child {
    border-bottom: 0;
}

.esqueleto {
    display: block;
    height: 14px;
    border-radius: 8px;
    background: linear-gradient(
        90deg,
        var(--hundido-local),
        color-mix(in srgb, var(--hundido-local) 40%, var(--superficie)),
        var(--hundido-local)
    );
    background-size: 300% 100%;
    animation: brillo 1.3s ease-in-out infinite;
}

.esqueleto-nombre { width: 32%; }
.esqueleto-dato { width: 46%; }

@keyframes brillo {
    from { background-position: 100% 0; }
    to { background-position: 0 0; }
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
    background: var(--resaltado);
    border-radius: 50%;
}

/* ---------- desde 560 px: las cuatro comidas en una fila ---------- */

@media (min-width: 560px) {
    .tabla-cupos tr {
        grid-template-columns: repeat(4, minmax(0, 1fr));
        padding: 18px 22px;
    }

    .celda-acciones > .boton {
        width: auto;
        justify-self: start;
    }

    .acciones {
        justify-content: flex-end;
    }

    .acciones .boton {
        flex: none;
        width: auto;
    }
}

/* ---------- desde 1024 px: tabla con encabezado marino ---------- */

@media (min-width: 1024px) {
    /* si no entra (por ejemplo, con muchas comidas), la tabla se desplaza dentro de la tarjeta y la página no */
    .desplazable {
        overflow-x: auto;
    }

    .tabla-cupos {
        display: table;
        border-collapse: separate;
        border-spacing: 0;
        font-size: 15px;
    }

    .tabla-cupos thead {
        display: table-header-group;
    }

    .tabla-cupos tbody {
        display: table-row-group;
    }

    .tabla-cupos tr {
        display: table-row;
        padding: 0;
        border: 0;
    }

    .tabla-cupos thead th {
        padding: 12px 14px;
        font-size: 0.8rem;
        font-weight: 650;
        font-stretch: 108%;
        letter-spacing: 0.03em;
        text-align: left;
        white-space: nowrap;
        color: var(--encabezado-tabla-texto, #fff);
        background: var(--th-fondo);
    }

    .tabla-cupos thead th:first-child { padding-left: 22px; }
    .tabla-cupos thead th:last-child { padding-right: 22px; }

    .tabla-cupos thead .col-comida {
        text-align: center;
    }

    /* sobre el marino, los íconos de comida van más claros para que se distingan */
    .tabla-cupos thead .comida-desayuno :deep(svg) { color: color-mix(in srgb, var(--desayuno) 70%, white); }
    .tabla-cupos thead .comida-almuerzo :deep(svg) { color: color-mix(in srgb, var(--almuerzo) 55%, white); }
    .tabla-cupos thead .comida-merienda :deep(svg) { color: color-mix(in srgb, var(--merienda) 65%, white); }
    .tabla-cupos thead .comida-luna :deep(svg) { color: color-mix(in srgb, var(--cena) 55%, white); }

    .tabla-cupos tbody th,
    .tabla-cupos tbody td {
        height: 64px;
        padding: 10px 14px;
        vertical-align: middle;
        border-bottom: 1px solid var(--linea);
    }

    .tabla-cupos tbody tr:last-child th,
    .tabla-cupos tbody tr:last-child td {
        border-bottom: 0;
    }

    .nombre-sector {
        padding-left: 22px !important;
        font-size: 0.97rem;
        font-weight: 700;
        font-stretch: 100%;
    }

    .etiqueta-celular {
        display: none;
    }

    .celda-cupo {
        display: table-cell;
        text-align: center;
    }

    .celda-cupo .error-campo {
        max-width: 140px;
        margin: 6px auto 0;
    }

    .cantidad {
        font-size: 1rem;
    }

    .celda-acciones {
        width: 1%;
        padding-right: 22px !important;
        text-align: right;
        white-space: nowrap;
    }

    .celda-acciones > .boton,
    .acciones .boton {
        width: auto;
    }

    .acciones {
        justify-content: flex-end;
    }

    .acciones .boton {
        flex: none;
    }

    .contador-boton {
        width: 34px;
        min-height: 38px;
    }

    .contador-valor {
        width: 46px;
    }

    /* en la fila que se edita todo se alinea arriba: si aparece un error, la fila crece hacia
       abajo y los contadores, el nombre y los botones no se mueven (con "middle" subían) */
    .tabla-cupos .fila-editando > th,
    .tabla-cupos .fila-editando > td {
        vertical-align: top;
        padding-top: 12px;   /* (64 px de fila − 41 px del contador) / 2 */
    }

    .tabla-cupos .fila-editando > .nombre-sector {
        padding-top: 21px;   /* centra el texto con los contadores */
    }

    .tabla-cupos .fila-editando > .celda-acciones {
        padding-top: 10px;   /* los botones miden 44 px */
    }

    .tabla-cupos tbody tr:not(.fila-editando):hover {
        background: color-mix(in srgb, var(--resaltado) 35%, var(--superficie));
    }
}

@media (prefers-reduced-motion: reduce) {
    .esqueleto,
    .girando {
        animation-duration: 0.001ms;
        animation-iteration-count: 1;
    }

    .boton:active:not(:disabled) {
        transform: none;
    }
}
</style>
