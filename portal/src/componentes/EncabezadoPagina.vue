<script setup>
/**
 * Encabezado de una pantalla (maqueta v3): ícono en un cuadrado, título expandido,
 * una bajada y, a la derecha, las acciones de la pantalla (slot "acciones").
 *
 * @example
 * <EncabezadoPagina icono="pedidos" titulo="Pedidos de Laboratorio" bajada="Un pedido por día…">
 *   <template #acciones><button class="boton boton-primario">Nuevo pedido</button></template>
 * </EncabezadoPagina>
 */
import IconoLinea from './IconoLinea.vue'

defineProps({
  /** nombre del ícono en componentes/IconoLinea.vue */
  icono: { type: String, default: null },
  titulo: { type: String, required: true },
  bajada: { type: String, default: null },
})
</script>

<template>
  <header class="encabezado">
    <span v-if="icono" class="cuadro"><IconoLinea :nombre="icono" :tamano="24" /></span>
    <div class="textos">
      <h1>{{ titulo }}</h1>
      <p v-if="bajada">{{ bajada }}</p>
    </div>
    <div v-if="$slots.acciones" class="acciones">
      <slot name="acciones" />
    </div>
  </header>
</template>

<style scoped>
.encabezado {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px 16px;
  margin-bottom: 20px;
}

.cuadro {
  display: grid;
  place-items: center;
  flex: none;
  width: 48px;
  height: 48px;
  color: #fff;
  background: linear-gradient(160deg, var(--barra), var(--datos));
  border-radius: 14px;
  box-shadow: var(--sombra-boton);
}

.textos {
  flex: 1;
  min-width: 200px;
}

h1 {
  font-size: clamp(1.5rem, 3vw, 2rem);
}

p {
  margin: 4px 0 0;
  color: var(--texto-suave);
}

.acciones {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

/* en el celular las acciones ocupan todo el ancho, debajo del título */
@media (max-width: 639px) {
  .acciones {
    width: 100%;
  }

  .acciones :slotted(.boton) {
    flex: 1;
  }
}
</style>
