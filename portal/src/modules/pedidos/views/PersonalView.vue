<script setup>
import { ref, onMounted } from 'vue';
import { obtenerPersonalSector } from '../api/personalApi';

// Variables reactivas -> cdo cambian de valor se actualiza automáticamente la vista
const personal = ref([])
const error = ref(null)
const pagina = ref(1)
const cargando = ref(false)

// Temporal para mí
const sectorId = 1

async function cargarPersonal() {
    console.log("¡Entré a cargarPersonal!")
    cargando.value = true
    error.value = null

    try {
        const rt = await obtenerPersonalSector(sectorId, pagina.value) 
        console.log("Respuesta de Flask:", rt)
        personal.value = rt.data

    } catch(err) {
        error.value = err.message

    } finally {
        cargando.value = false
    }   
}

onMounted(() => { // onMounted es un fn que permite ejecutar código cuando el componente se monta en la vista (osea cdo incorpora los elementos del template al dom)
        console.log("¡Se ejecutó onMounted!")
        cargarPersonal()
    })
    
</script>

<template>
    <main>
        <h1>Personal del sector</h1>
        
        <p v-if="cargando">Cargando personal ⚙️</p>
        <p v-else-if="error">{{ error }}</p>
        <p v-else-if="personal.length === 0">No hay personal en este sector.</p>

        <table v-else>
            <thead>
                <tr>
                    <th>Nombre</th>
                    <th>Apellido</th>
                    <th>DNI</th>
                    <th>Tipo de menú</th>
                </tr>
            </thead>

            <tbody>
                <tr v-for="persona in personal" :key="persona.id">
                    <td>{{ persona.nombre }}</td>
                    <td>{{ persona.apellido }}</td>
                    <td>{{ persona.dni }}</td>
                    <td>{{ persona.menu?.nombre ?? 'Sin menú'  }}</td>
                </tr>
            </tbody>
        </table>

    </main>
</template>