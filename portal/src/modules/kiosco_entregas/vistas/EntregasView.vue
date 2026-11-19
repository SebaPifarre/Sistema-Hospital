```vue
<script setup>
import { onMounted, ref } from 'vue'
import { listarEntregas, } from '../servicio'

const entregas = ref([])

async function cargar() {
  entregas.value = (await listarEntregas({ page: 1 })).entregas
}

onMounted(cargar)
</script>
```