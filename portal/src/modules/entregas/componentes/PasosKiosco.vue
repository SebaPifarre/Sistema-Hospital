<script setup>
/**
 * Los tres pasos del kiosco: 1 Buscar — 2 Revisar el retiro — 3 Entregar.
 *
 * Pendiente en gris, actual con el degradé de "hoy" y número blanco, hecho en celeste.
 */
defineProps({
  /** paso actual: 1, 2 o 3. */
  actual: { type: Number, required: true },
})

const PASOS = ['Buscar', 'Revisar el retiro', 'Entregar']
</script>

<template>
  <ol class="pasos" aria-label="Pasos de la entrega">
    <li
      v-for="(nombre, i) in PASOS"
      :key="nombre"
      class="paso"
      :class="{ actual: actual === i + 1, hecho: actual > i + 1 }"
      :aria-current="actual === i + 1 ? 'step' : undefined"
    >
      <span class="numero numeros" aria-hidden="true">{{ i + 1 }}</span>
      <span class="nombre">{{ nombre }}</span>
      <span class="union" aria-hidden="true" />
    </li>
  </ol>
</template>

<style scoped>
.pasos {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.paso {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
  font-weight: 620;
  color: var(--texto-suave);
}

.numero {
  display: grid;
  width: 26px;
  height: 26px;
  font-size: 13px;
  font-weight: 760;
  place-items: center;
  background: var(--hundido);
  border-radius: 50%;
}

.actual {
  color: var(--texto);
  font-weight: 700;
}

.actual .numero {
  color: #fff;
  background: var(--degrade-hoy);
}

.hecho .numero {
  color: var(--tinta);
  background: var(--celeste);
}

.union {
  width: 34px;
  height: 2px;
  background: var(--borde-fuerte);
}

.paso:last-child .union {
  display: none;
}

@media (width <= 520px) {
  .nombre {
    display: none;
  }

  .actual .nombre {
    display: inline;
  }
}
</style>
