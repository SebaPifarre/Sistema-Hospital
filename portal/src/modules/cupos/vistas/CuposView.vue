<script setup>
    import { onMounted, ref } from 'vue'
    import EncabezadoPagina from '@/componentes/EncabezadoPagina.vue'
    import { listarCuposPorSector } from '@/../servicio'

    const sectores = ref([])

    const cargando = ref(true)

    async function cargarPagina() {
        cargando.value = true
        try {
            const respuesta = await listarCuposPorSector()
            sectores.value = respuesta.data
        }
        catch {
            // No va nada porque ya lo muestra el cliente
        }
        finally {
            cargando.value = false
        }
    }

onMounted(cargar)

</script>

<template>
    <EncabezadoPagina icono="cupos" titulo="cupos" bajada="Cantidad de Comensales por sector y comida" />
    <p v-if="cargando">Cargando...</p>
    <table v-else>
        <thead>
            <tr>
                <th scope="col">Sector</th>
                <th scope="col" v-for="cupo in sectores[0]?.cupos"> {{ cupo.comida }} :key="cupo.id_tipo_comida"</th>
            </tr>
        </thead>
        <tbody>
            <tr v-for="sector in sectores" :key="sector.id_sector">
                <th scope="row">{{ sector.sector }}</th>
                <td v-for="cupo in sector.cupos" :key="cupo.id_tipo_comida">{{ cupo.cantidad ?? '—' }}</td>
            </tr>
        </tbody>
    </table>
</template>