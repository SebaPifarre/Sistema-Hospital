/** Utilidades compartidas para construir opciones, colores y etiquetas de Chart.js en reportes. */

/**
 * Lee un token de color del tema activo, con un valor alternativo para el primer render.
 *
 * @param {string} token Nombre CSS del color, por ejemplo `--texto-suave`.
 * @param {string} alternativo Color usado si el documento o el token no están disponibles.
 * @returns {string} Color CSS resuelto.
 */
export function colorTema(token, alternativo) {
  if (typeof document === 'undefined') return alternativo
  return getComputedStyle(document.documentElement).getPropertyValue(token).trim() || alternativo
}

/**
 * Devuelve colores distinguibles también cuando hay más series que colores institucionales.
 *
 * @param {number} indice Posición de la serie en el conjunto de datos.
 * @returns {string} Color CSS asignado a la serie.
 */
export function colorSerie(indice) {
  const paleta = ['#2878b5', '#db8b24', '#3b9465', '#b45266', '#7454a3', '#31959a', '#bd5a24', '#61783a']
  return indice < paleta.length ? paleta[indice] : `hsl(${(indice * 137.508) % 360} 62% 44%)`
}

/**
 * Convierte etiquetas largas en líneas para mantener legible el eje de categorías.
 *
 * @param {string} etiqueta Texto que se va a distribuir en líneas.
 * @param {number} [maximoCaracteres=22] Longitud aproximada máxima de cada línea.
 * @returns {string[]} Líneas de texto para el callback de ticks de Chart.js.
 */
export function envolverEtiqueta(etiqueta, maximoCaracteres = 22) {
  const palabras = String(etiqueta).split(/\s+/)
  const lineas = []
  let linea = ''

  for (const palabra of palabras) {
    const siguiente = linea ? `${linea} ${palabra}` : palabra
    if (siguiente.length > maximoCaracteres && linea) {
      lineas.push(linea)
      linea = palabra
    } else {
      linea = siguiente
    }
  }

  if (linea) lineas.push(linea)
  return lineas
}

/**
 * Crea las opciones de escalas, tooltips y presentación para gráficos de barras horizontales.
 *
 * @param {string[]} etiquetas Categorías que aparecen en el eje vertical.
 * @param {number} revisionTema Contador reactivo que fuerza la lectura de colores del tema.
 * @param {string} [unidad='comidas'] Unidad mostrada en el tooltip.
 * @returns {object} Opciones compatibles con Chart.js.
 */
export function opcionesBarras(etiquetas, revisionTema, unidad = 'comidas') {
  void revisionTema
  const texto = colorTema('--texto-suave', '#4f6578')
  const borde = colorTema('--borde', '#d3e3e8')

  return {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    indexAxis: 'y',
    layout: { padding: { right: 68 } },
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          title: (items) => etiquetas[items[0]?.dataIndex] ?? '',
          label: (item) => `${Number(item.raw ?? 0).toLocaleString('es-AR')} ${unidad}`,
        },
      },
    },
    scales: {
      x: {
        beginAtZero: true,
        ticks: {
          precision: 0,
          color: texto,
          callback: (valor) => Number(valor).toLocaleString('es-AR'),
        },
        grid: { color: borde },
      },
      y: {
        ticks: {
          autoSkip: false,
          color: texto,
          callback(valor) {
            return envolverEtiqueta(etiquetas[valor] ?? this.getLabelForValue(valor))
          },
        },
        grid: { display: false },
      },
    },
  }
}

/**
 * Crea opciones para líneas con eje numérico y decimación de series extensas.
 *
 * @param {string[]} etiquetas Etiquetas temporales o de agrupación en el eje horizontal.
 * @param {number} revisionTema Contador reactivo que fuerza la lectura de colores del tema.
 * @param {{mostrarLeyenda?: boolean}} [configuracion] Permite ocultar la leyenda interna si se dibuja una propia.
 * @returns {object} Opciones compatibles con Chart.js.
 */
export function opcionesLinea(etiquetas, revisionTema, { mostrarLeyenda = true } = {}) {
  void revisionTema
  const texto = colorTema('--texto-suave', '#4f6578')
  const borde = colorTema('--borde', '#d3e3e8')

  return {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    normalized: true,
    parsing: false,
    interaction: { mode: 'nearest', intersect: false },
    plugins: {
      legend: {
        display: mostrarLeyenda,
        position: 'top',
        labels: { color: texto, usePointStyle: true, boxWidth: 8 },
      },
      decimation: { enabled: true, algorithm: 'lttb', threshold: 1000, samples: 500 },
      tooltip: {
        callbacks: {
          title: (items) => etiquetas.length === 1
            ? etiquetas[0]
            : etiquetas[Math.round(items[0]?.parsed.x ?? 0)] ?? '',
          label: (item) => `${item.dataset.label}: ${Number(item.parsed.y ?? 0).toLocaleString('es-AR')}`,
        },
      },
    },
    scales: {
      x: {
        type: 'linear',
        min: 0,
        max: Math.max(etiquetas.length - 1, 1),
        ticks: {
          color: texto,
          autoSkip: true,
          maxTicksLimit: 8,
          stepSize: etiquetas.length === 1 ? 0.5 : undefined,
          callback: (valor) => etiquetas.length === 1
            ? (Math.abs(valor - 0.5) < 0.01 ? etiquetas[0] : '')
            : etiquetas[Math.round(valor)] ?? '',
        },
        grid: { display: false },
      },
      y: {
        beginAtZero: true,
        ticks: { precision: 0, color: texto },
        grid: { color: borde },
      },
    },
  }
}
