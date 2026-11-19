<script setup>
/**
 * Ícono de línea (estilo de la maqueta v3), dibujado en SVG.
 *
 * @example
 * <IconoLinea nombre="pedidos" />
 */
import { computed } from 'vue'

const props = defineProps({
  /** nombre del ícono: una de las claves de TRAZOS */
  nombre: { type: String, required: true },
  /** tamaño en px */
  tamano: { type: [Number, String], default: 18 },
})

// cada ícono es una lista de trazos (atributo d de <path>) en una grilla de 24x24
const TRAZOS = {
  pedidos: ['M9 4h6v3H9z', 'M8 5.5H6.5A1.5 1.5 0 0 0 5 7v12.5A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V7a1.5 1.5 0 0 0-1.5-1.5H16', 'M9 12h6M9 16h4'],
  personal: ['M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z', 'M2.5 20a6.5 6.5 0 0 1 13 0', 'M16 4.5a3.5 3.5 0 0 1 0 6.5', 'M18 14a6.5 6.5 0 0 1 3.5 6'],
  cupos: ['M12 3a9 9 0 1 0 9 9h-9z', 'M15 3.5A9 9 0 0 1 20.5 9H15z'],
  residentes: ['M10 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z', 'M3.5 20a6.5 6.5 0 0 1 11-4.7', 'M15.5 18l2 2 4-4'],
  reportes: ['M4 20h16', 'M7 16v-5', 'M12 16V6', 'M17 16v-8'],
  descargar: ['M12 3v12', 'M7 10l5 5 5-5', 'M4 19h16'],
  tabla: ['M4 5h16v14H4z', 'M4 10h16M9 5v14M15 5v14'],
  ajustes: ['M4 7h9M17 7h3M4 17h3M11 17h9', 'M13 4v6M7 14v6'],
  buscar: ['M10.8 18a7.2 7.2 0 1 0 0-14.4 7.2 7.2 0 0 0 0 14.4z', 'M16 16l5 5'],
  reloj: ['M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z', 'M12 7v5l3 2'],
  entregas: ['M3 7h11v11H3z', 'M14 11h4l3 3v4h-7z', 'M7 21a2 2 0 1 0 0-4 2 2 0 0 0 0 4z', 'M18 21a2 2 0 1 0 0-4 2 2 0 0 0 0 4z'],
  info: ['M12 11v6', 'M12 7h.01', 'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z'],
  autorizaciones: ['M4 13l4-9h8l4 9v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z', 'M4 13h5l1 2h4l1-2h5'],
  kiosco: ['M7 3h10a1.5 1.5 0 0 1 1.5 1.5v15A1.5 1.5 0 0 1 17 21H7a1.5 1.5 0 0 1-1.5-1.5v-15A1.5 1.5 0 0 1 7 3z', 'M11 18h2'],
  calendario: ['M5 6h14a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1z', 'M4 10h16M8 3v4M16 3v4'],
  perfil: ['M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M4.5 21a7.5 7.5 0 0 1 15 0'],
  salir: ['M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3', 'M10 8l-4 4 4 4', 'M6 12h10'],
  flecha: ['M7 10l5 5 5-5'],
  candado: ['M7 11V8a5 5 0 0 1 10 0v3', 'M6 11h12a1 1 0 0 1 1 1v8a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-8a1 1 0 0 1 1-1z'],
  inicio: ['M4 11l8-7 8 7', 'M6 9.5V20h12V9.5'],
  sol: ['M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', 'M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4'],
  luna: ['M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z'],
  // comidas: taza, cubiertos y mate (la cena usa "luna")
  desayuno: ['M10 2.5v2M14 2.5v2M6 2.5v2', 'M16 8a1 1 0 0 1 1 1v7.5a4.5 4.5 0 0 1-4.5 4.5h-5A4.5 4.5 0 0 1 3 16.5V9a1 1 0 0 1 1-1h12zm1 1h1a3.5 3.5 0 0 1 0 7h-1'],
  almuerzo: ['M3 2.5V9a2 2 0 0 0 2 2h3a2 2 0 0 0 2-2V2.5', 'M6.5 2.5v19', 'M20 15V2.5a5 5 0 0 0-5 5V13a2 2 0 0 0 2 2h3zm0 0v6.5'],
  merienda: ['M6.6 9.5h10.8c1 1.7 1.6 3.3 1.6 5.2a7 7 0 0 1-14 0c0-1.9.6-3.5 1.6-5.2z', 'M5.5 9.5h13', 'M13.5 9.5l3.8-7', 'M16.2 2.5h2.8'],
  // kiosco: acciones y estados
  check: ['M5 12.5l4.5 4.5L19 7.5'],
  cerrar: ['M6 6l12 12', 'M18 6L6 18'],
  menos: ['M5 12h14'],
  mas: ['M5 12h.01', 'M12 12h.01', 'M19 12h.01'],
  alerta: ['M12 3.5l9.5 16.5h-19z', 'M12 10v4.5', 'M12 17.5h.01'],
  caja: ['M3.5 7.5L12 3l8.5 4.5v9L12 21l-8.5-4.5z', 'M3.5 7.5L12 12l8.5-4.5', 'M12 12v9'],
  sector: ['M5 21V4.5A1.5 1.5 0 0 1 6.5 3h8A1.5 1.5 0 0 1 16 4.5V21', 'M16 9h2.5a1.5 1.5 0 0 1 1.5 1.5V21', 'M3 21h18', 'M9 7h3M9 11h3M9 15h3'],
  numeral: ['M9 4L7 20M17 4l-2 16', 'M4.5 9h16M3.5 15h16'],
  texto: ['M5 6V4.5h14V6', 'M12 4.5v15', 'M9 19.5h6'],
  'usuario-mas': ['M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7z', 'M2.5 20a6.5 6.5 0 0 1 12.5-2.5', 'M19 8v6M16 11h6'],
  'flecha-izq': ['M15 6l-6 6 6 6'],
  'sin-conexion': ['M3 3l18 18', 'M5 12.8a10 10 0 0 1 3.2-2.2', 'M2 8.8a15 15 0 0 1 5-3', 'M12.5 5a15 15 0 0 1 9.5 3.8', 'M9 16.2a5 5 0 0 1 6 0', 'M12 20h.01'],
  hoja: ['M6 19c-1-9 4-14 14-14 0 10-5 15-14 14z', 'M6 19c3-5 6-8 10-11'],
  'sin-tacc': ['M12 21.5V8.5', 'M12 12.5c-2.4 0-4-1.5-4.4-4 2.4 0 4 1.5 4.4 4z', 'M12 12.5c2.4 0 4-1.5 4.4-4-2.4 0-4 1.5-4.4 4z', 'M12 17c-2.4 0-4-1.5-4.4-4 2.4 0 4 1.5 4.4 4z', 'M12 17c2.4 0 4-1.5 4.4-4-2.4 0-4 1.5-4.4 4z', 'M12 8.5c-1.2-1.1-1.2-3 0-4.5 1.2 1.5 1.2 3.4 0 4.5z', 'M3.5 3.5l17 17'],
  // formularios
  email: ['M4 5.5h16a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1z', 'M3.5 7l8.5 6 8.5-6'],
  llave: ['M8 20a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9z', 'M11.2 12.3L20 3.5', 'M17 6.5l2.5 2.5', 'M14.5 9l2 2'],
  ojo: ['M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12z', 'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z'],
  'ojo-tachado': ['M3 3l18 18', 'M10.6 5.6a9.6 9.6 0 0 1 1.4-.1c6 0 9.5 6.5 9.5 6.5a17 17 0 0 1-2.9 3.7', 'M6.6 6.6C3.9 8.3 2.5 12 2.5 12S6 18.5 12 18.5c1.7 0 3.2-.5 4.5-1.2', 'M9.9 9.9a3 3 0 0 0 4.2 4.2'],
}

const trazos = computed(() => TRAZOS[props.nombre] ?? [])
</script>

<template>
  <svg
    :width="tamano"
    :height="tamano"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
  >
    <path v-for="d in trazos" :key="d" :d="d" />
  </svg>
</template>
