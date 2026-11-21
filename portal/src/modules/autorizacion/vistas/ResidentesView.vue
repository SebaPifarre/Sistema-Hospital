<script setup>
    import { computed, onMounted, ref, watch } from 'vue'
    import CampoFormulario from '@/componentes/CampoFormulario.vue'
    import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
    import IconoLinea from '@/componentes/IconoLinea.vue'
    import { listarMenus } from '@/api/catalogos'
    import { useFormulario } from '@/composables/useFormulario'
    import { useAvisosStore } from '@/stores/avisos'
    import { formatoCorto, hoy, rangoDeFechas } from '@/utils/fechas'
    import {
        generarAlmuerzosResidentes,
        listarAlmuerzosAsignados,
        listarResidentesActivos,
    } from '../servicio'
    import { reglasResidentes } from '../validaciones'

    const avisos = useAvisosStore()

    const residentes = ref([])
    const menus = ref({})
    const excluidos = ref(new Set())
    const conAlmuerzo = ref(new Set())
    const cargando = ref(true)
    const errorCarga = ref(false)
    const resultado = ref(null)

    const { valores, errores, enviando, enviar } = useFormulario(
        { fecha_inicio: hoy(), fecha_fin: hoy() },
        reglasResidentes,
    )

    const dias = computed(() => {
        const { fecha_inicio: desde, fecha_fin: hasta } = valores
        if (!desde || !hasta || desde > hasta) return []
        return rangoDeFechas(desde, hasta)
    })

    function diasLibres(persona) {
        return dias.value.filter((dia) => !conAlmuerzo.value.has(`${persona.id}|${dia}`))
    }

    function yaTiene(persona) {
        return dias.value.length > 0 && diasLibres(persona).length === 0
    }

    const disponibles = computed(() => residentes.value.filter((persona) => !yaTiene(persona)))
    const conAlmuerzoEnTodo = computed(() => residentes.value.filter(yaTiene))
    const incluidos = computed(() =>
        disponibles.value.filter((persona) => !excluidos.value.has(persona.id)),
    )
    const almuerzos = computed(() =>
        incluidos.value.reduce((suma, persona) => suma + diasLibres(persona).length, 0),
    )

    async function buscarAlmuerzos() {
        const { fecha_inicio: desde, fecha_fin: hasta } = valores
        if (!dias.value.length) return
        const asignados = await listarAlmuerzosAsignados(desde, hasta).catch(() => new Set())
        if (desde === valores.fecha_inicio && hasta === valores.fecha_fin) {
            conAlmuerzo.value = asignados
        }
    }

    function alternar(persona) {
        const nuevos = new Set(excluidos.value)
        if (nuevos.has(persona.id)) nuevos.delete(persona.id)
        else nuevos.add(persona.id)
        excluidos.value = nuevos
    }

    async function cargar() {
        cargando.value = true
        errorCarga.value = false
        try {
            const [lista, listaMenus] = await Promise.all([
                listarResidentesActivos(),
                listarMenus(),
            ])
            residentes.value = [...lista].sort((a, b) =>
                `${a.apellido} ${a.nombre}`.localeCompare(`${b.apellido} ${b.nombre}`),
            )
            menus.value = Object.fromEntries(listaMenus.map((menu) => [menu.id, menu.nombre]))
        } catch {
            errorCarga.value = true
        } finally {
            cargando.value = false
        }
    }

    async function generar() {
        resultado.value = null
        const ok = await enviar(async (datos) => {
            resultado.value = await generarAlmuerzosResidentes(
                datos.fecha_inicio,
                datos.fecha_fin,
                [...excluidos.value],
            )
        }).catch(() => false)
        if (!ok) return
        buscarAlmuerzos()
        const generados = resultado.value.generados
        if (generados === 0) avisos.avisar('No se generó ningún almuerzo', 'info')
        else
            avisos.avisar(
                `Se ${generados === 1 ? 'generó 1 almuerzo' : `generaron ${generados} almuerzos`}`,
                'exito',
            )
    }

    watch(dias, buscarAlmuerzos)

    onMounted(() => {
        cargar()
        buscarAlmuerzos()
    })
</script>

<template>
    <EncabezadoPagina icono="residentes" titulo="Almuerzos de residentes" />

    <form class="tarjeta hoja" novalidate @submit.prevent="generar">
        <div class="fechas">
            <CampoFormulario
                id="fecha_inicio"
                etiqueta="Desde"
                :error="errores.fecha_inicio"
                v-slot="{ aria }"
            >
                <input
                    id="fecha_inicio"
                    v-model="valores.fecha_inicio"
                    type="date"
                    :min="hoy()"
                    v-bind="aria"
                />
            </CampoFormulario>
            <CampoFormulario
                id="fecha_fin"
                etiqueta="Hasta"
                :error="errores.fecha_fin"
                v-slot="{ aria }"
            >
                <input
                    id="fecha_fin"
                    v-model="valores.fecha_fin"
                    type="date"
                    :min="valores.fecha_inicio || hoy()"
                    v-bind="aria"
                />
            </CampoFormulario>
        </div>

        <h2 class="titulo-lista">
            Residentes activos
            <small v-if="!cargando && !errorCarga"
                >{{ incluidos.length }} de {{ disponibles.length }}</small
            >
        </h2>

        <div v-if="cargando" class="estado" aria-busy="true">Cargando residentes…</div>

        <div v-else-if="errorCarga" class="estado">
            <p>No se pudieron cargar los residentes</p>
            <button type="button" class="boton boton-secundario" @click="cargar">Reintentar</button>
        </div>

        <p v-else-if="residentes.length === 0" class="estado">No hay residentes activos</p>

        <p v-else-if="disponibles.length === 0" class="estado">
            Todos ya tienen almuerzo en esas fechas
        </p>

        <ul v-else class="residentes">
            <li v-for="persona in disponibles" :key="persona.id">
                <label class="residente" :class="{ excluido: excluidos.has(persona.id) }">
                    <input
                        type="checkbox"
                        :checked="!excluidos.has(persona.id)"
                        @change="alternar(persona)"
                    />
                    <span class="datos">
                        <b>{{ persona.nombre }} {{ persona.apellido }}</b>
                        <small class="numeros">DNI {{ persona.dni }}</small>
                    </span>
                    <small class="menu">{{ menus[persona.menu_id] }}</small>
                </label>
            </li>
        </ul>

        <template v-if="!cargando && !errorCarga && conAlmuerzoEnTodo.length">
            <h2 class="titulo-lista">
                Ya tienen almuerzo
                <small>{{ conAlmuerzoEnTodo.length }}</small>
            </h2>
            <ul class="residentes">
                <li v-for="persona in conAlmuerzoEnTodo" :key="persona.id">
                    <div class="residente con-almuerzo">
                        <IconoLinea nombre="almuerzo" :tamano="20" />
                        <span class="datos">
                            <b>{{ persona.nombre }} {{ persona.apellido }}</b>
                            <small class="numeros">DNI {{ persona.dni }}</small>
                        </span>
                        <small class="menu">{{ menus[persona.menu_id] }}</small>
                    </div>
                </li>
            </ul>
        </template>

        <div class="barra-accion">
            <span>
                <b class="numeros">{{ almuerzos }}</b>
                {{ almuerzos === 1 ? 'almuerzo' : 'almuerzos' }}
            </span>
            <button
                type="submit"
                class="boton boton-primario"
                :disabled="enviando || cargando || (dias.length > 0 && almuerzos === 0)"
            >
                <IconoLinea nombre="residentes" :tamano="17" />
                {{ enviando ? 'Generando…' : 'Generar almuerzos' }}
            </button>
        </div>
    </form>

    <section v-if="resultado" class="tarjeta hoja resultado" aria-live="polite">
        <h2>
            {{ resultado.generados }}
            {{ resultado.generados === 1 ? 'almuerzo generado' : 'almuerzos generados' }}
        </h2>
        <template v-if="resultado.omitidos.length">
            <h3>Omitidos</h3>
            <ul class="omitidos">
                <li
                    v-for="omitido in resultado.omitidos"
                    :key="`${omitido.person_id}-${omitido.fecha}`"
                >
                    <b>{{ omitido.nombre }} {{ omitido.apellido }}</b>
                    <span class="numeros">{{
                        formatoCorto(String(omitido.fecha).slice(0, 10))
                    }}</span>
                    <span>{{ omitido.detalle }}</span>
                </li>
            </ul>
        </template>
    </section>
</template>

<style scoped>
.hoja {
    padding: 22px;
}

.fechas {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 220px));
    gap: 14px;
}

.titulo-lista {
    display: flex;
    align-items: baseline;
    gap: 10px;
    margin: 24px 0 12px;
    font-size: 17px;
}

.titulo-lista small {
    font-size: 13px;
    font-weight: 500;
    color: var(--texto-suave);
}

.residentes {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 10px;
    margin: 0;
    padding: 0;
    list-style: none;
}

.residente {
    display: flex;
    align-items: center;
    gap: 12px;
    min-height: 60px;
    padding: 10px 14px;
    border: 1px solid var(--borde);
    border-radius: 12px;
    cursor: pointer;
}

.residente input {
    width: 20px;
    height: 20px;
    flex: none;
    accent-color: var(--activo);
}

.residente:has(input:focus-visible) {
    box-shadow: var(--foco);
}

.datos {
    display: flex;
    flex: 1;
    flex-direction: column;
    min-width: 0;
}

.datos small,
.menu {
    font-size: 12.5px;
    color: var(--texto-suave);
}

.excluido {
    background: var(--hundido);
    border-style: dashed;
}

.excluido .datos b {
    text-decoration: line-through;
    color: var(--texto-suave);
}

.con-almuerzo {
    color: var(--texto-suave);
    background: var(--hundido);
    cursor: default;
}

.con-almuerzo :deep(svg) {
    flex: none;
    color: var(--almuerzo);
}

.estado {
    margin: 0;
    padding: 24px 0;
    color: var(--texto-suave);
}

.barra-accion {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-top: 20px;
    padding-top: 16px;
    border-top: 1px solid var(--borde);
}

.resultado {
    margin-top: 20px;
}

.resultado h2 {
    margin: 0;
    font-size: 17px;
}

.resultado h3 {
    margin: 16px 0 8px;
    font-size: 14px;
    color: var(--texto-suave);
}

.omitidos {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin: 0;
    padding: 0;
    list-style: none;
}

.omitidos li {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 10px;
}

@media (max-width: 767px) {
    .hoja {
        padding: 16px;
    }

    .fechas {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .barra-accion .boton {
        width: 100%;
    }
}
</style>
