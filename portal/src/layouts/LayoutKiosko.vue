<script setup>
/**
 * Layout del kiosco del Sector Comedor (tablet, solo con el tacto).
 *
 * Pantalla completa, sin menú de navegación. La barra
 * celeste lleva el logo y quién atiende, la comida en curso en el centro (sobre el arco
 * del día), si hay conexión con la API, el reloj y el botón de la esquina que abre el
 * turno. Si se cae la conexión, aparece una banda roja y la pantalla deshabilita las
 * acciones. Debajo va la pantalla de la ruta (RouterView).
 */
import { computed, onBeforeUnmount, onMounted } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import BotonTema from '@/componentes/BotonTema.vue'
import { useUsuario } from '@/stores/useUsuario'
import { horaLocal } from '@/utils/fechas'
import logo from '@/recursos/imagenes/logo-hospital.png'
import { useKioscoStore } from '@/modules/entregas/useKiosco'
import { useConexion } from '@/modules/entregas/useConexion'
import MiniArco from '@/modules/entregas/componentes/MiniArco.vue'
import PanelTurno from '@/modules/entregas/componentes/PanelTurno.vue'

const kiosco = useKioscoStore()
const { nombre, apellido } = useUsuario()

useConexion()
onMounted(() => kiosco.iniciar())
onBeforeUnmount(() => kiosco.detener())

// la hora del hospital (Buenos Aires), no la del dispositivo
const reloj = computed(() => horaLocal(kiosco.ahora.toISOString()))
</script>

<template>
  <div class="kiosco">
    <header class="barra">
      <div class="marca">
        <img :src="logo" alt="Hospital Sor María Ludovica" class="logo" />
        <div class="marca-texto">
          <strong>Comedor</strong>
          <span>Atiende {{ nombre }} {{ apellido }}</span>
        </div>
      </div>

      <div class="comida" role="status" aria-live="polite">
        <MiniArco :activa="kiosco.comidaId" />
        <div class="comida-texto">
          <strong class="comida-nombre">{{ kiosco.comida?.nombre }}</strong>
          <span class="comida-hasta numeros">hasta las {{ kiosco.comida?.hasta }}</span>
          <span v-if="kiosco.esManual" class="comida-manual">Elegida a mano</span>
        </div>
      </div>

      <div class="derecha">
        <span class="conexion" :class="{ sin: !kiosco.enLinea }" role="status">
          <span class="punto" aria-hidden="true" />
          {{ kiosco.enLinea ? 'En línea' : 'Sin conexión' }}
        </span>
        <time class="reloj numeros">{{ reloj }}</time>
        <BotonTema grande />
        <button
          type="button"
          class="mas"
          aria-label="Abrir el turno y las opciones"
          aria-haspopup="dialog"
          @click="kiosco.turnoAbierto = true"
        >
          <IconoLinea nombre="mas" :tamano="26" />
        </button>
      </div>
    </header>

    <div>
      <p v-if="!kiosco.enLinea" class="banda" role="alert">
        <IconoLinea nombre="sin-conexion" :tamano="20" />
        Se perdió la conexión con el servidor. Reintentamos solos; mientras tanto no se pueden
        buscar personas ni registrar entregas.
      </p>
    </div>

    <main class="contenido">
      <router-view />
    </main>

    <PanelTurno v-if="kiosco.turnoAbierto" />
  </div>
</template>

<style scoped>
.kiosco {
  display: grid;
  grid-template-rows: auto auto minmax(0, 1fr);
  height: 100dvh;
  overflow: hidden;
  background: var(--fondo);
}

.barra {
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  align-items: center;
  justify-content: space-between;
  min-height: 86px;
  padding: 12px 24px;
  color: var(--barra-texto);
  background: linear-gradient(100deg, var(--barra) 0%, var(--barra-2) 100%);
  box-shadow:
    0 1px 0 rgb(13 42 71 / 12%),
    0 10px 24px -16px rgb(13 42 71 / 55%);
}

.marca {
  display: flex;
  gap: 14px;
  align-items: center;
}

.logo {
  height: 56px;
}

.marca-texto {
  display: grid;
  padding-left: 14px;
  border-left: 1.5px solid rgb(13 42 71 / 25%);
}

.marca-texto strong {
  font-size: 16px;
  font-stretch: 118%;
  font-weight: 760;
}

.marca-texto span {
  font-size: 12.5px;
  opacity: 0.8;
}

.comida {
  display: flex;
  gap: 12px;
  align-items: center;
  min-height: 64px;
  padding: 6px 18px 6px 8px;
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 8px 18px -10px rgb(13 42 71 / 60%);
}

.comida-texto {
  display: grid;
}

.comida-nombre {
  font-size: 21px;
  font-stretch: 118%;
  font-weight: 760;
  line-height: 1.1;
  color: var(--tinta);
}

.comida-hasta {
  font-size: 13.5px;
  color: var(--barra-texto-suave);
}

.comida-manual {
  font-size: 12.5px;
  font-weight: 650;
  color: #8a4d00;
}

.derecha {
  display: flex;
  gap: 14px;
  align-items: center;
}

.conexion {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  min-height: 38px;
  padding: 0 14px;
  font-size: 13.5px;
  font-weight: 650;
  color: var(--tinta);
  background: #fff;
  border-radius: 999px;
}

.punto {
  width: 9px;
  height: 9px;
  background: var(--autorizado-solido);
  border-radius: 50%;
  animation: pulso 2.2s ease-out infinite;
}

.conexion.sin {
  color: #fff;
  background: var(--rechazado-solido);
}

.conexion.sin .punto {
  background: #fff;
  animation: none;
}

.reloj {
  font-size: 30px;
  font-stretch: 112%;
  font-weight: 760;
  color: var(--tinta);
}

.mas {
  display: grid;
  width: 52px;
  height: 52px;
  color: var(--tinta);
  cursor: pointer;
  touch-action: manipulation;
  background: rgb(255 255 255 / 90%);
  border: 0;
  border-radius: 14px;
  place-items: center;
}

.mas:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.banda {
  display: flex;
  gap: 10px;
  align-items: center;
  margin: 0;
  padding: 12px 24px;
  font-weight: 600;
  color: #fff;
  background: var(--rechazado-solido);
}

.contenido {
  min-height: 0;
}

@keyframes pulso {
  0% {
    box-shadow: 0 0 0 0 rgb(29 135 87 / 50%);
  }
  70%,
  100% {
    box-shadow: 0 0 0 9px rgb(29 135 87 / 0%);
  }
}

/* tablet vertical y pantallas chicas: la comida en curso ocupa todo el ancho de la barra */
@media (width <= 900px) and (orientation: portrait), (width <= 760px) {
  .comida {
    flex: 1 1 100%;
    order: 3;
  }

  .reloj {
    font-size: 24px;
  }
}

@media (width <= 600px) {
  .marca-texto span {
    display: none;
  }
}
</style>
