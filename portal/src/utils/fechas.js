/**
 * Fechas como texto "AAAA-MM-DD", que es como las manda y las recibe la API
 * (y como las da el <input type="date">).
 *
 * Nunca usar new Date('2026-11-18'): JavaScript lo toma como medianoche UTC y en
 * Argentina (UTC-3) eso es el 17 a las 21 h, un día antes. Acá las fechas se arman
 * con new Date(año, mes, día), que usa la hora local.
 *
 * Como "AAAA-MM-DD" ordena igual que las fechas, se pueden comparar con < y >.
 */

const DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado']
const DIAS_CORTOS = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb']
const MESES = [
    'enero',
    'febrero',
    'marzo',
    'abril',
    'mayo',
    'junio',
    'julio',
    'agosto',
    'septiembre',
    'octubre',
    'noviembre',
    'diciembre',
]

const dosCifras = (n) => String(n).padStart(2, '0')

/** Date → "AAAA-MM-DD" (hora local). */
export function aTexto(fecha) {
    return `${fecha.getFullYear()}-${dosCifras(fecha.getMonth() + 1)}-${dosCifras(fecha.getDate())}`
}

/** "AAAA-MM-DD" → Date a la medianoche local. */
export function aFecha(texto) {
    const [anio, mes, dia] = texto.split('-').map(Number)
    return new Date(anio, mes - 1, dia)
}

export function hoy() {
    return aTexto(new Date())
}

export function sumarDias(texto, dias) {
    const fecha = aFecha(texto)
    fecha.setDate(fecha.getDate() + dias)
    return aTexto(fecha)
}

/** Todas las fechas entre dos fechas, incluidas las dos. */
export function rangoDeFechas(desde, hasta) {
    const fechas = []
    for (let fecha = desde; fecha <= hasta; fecha = sumarDias(fecha, 1)) fechas.push(fecha)
    return fechas
}

/** Lunes de la semana de esa fecha. */
export function inicioDeSemana(texto) {
    const diasDesdeElLunes = (aFecha(texto).getDay() + 6) % 7 // getDay(): domingo = 0
    return sumarDias(texto, -diasDesdeElLunes)
}

/** Domingo de la semana de esa fecha. */
export function finDeSemana(texto) {
    return sumarDias(inicioDeSemana(texto), 6)
}

/**
 * La fecha con pedidos más cercana antes o después de una fecha.
 *
 * @param {{fecha: string}[]} fechas - lo que devuelve GET /api/authorization-dates.
 * @param {string} desde - fecha de partida, que no cuenta.
 * @param {1|-1} direccion - 1 para la siguiente, -1 para la anterior.
 * @returns {string|null} la fecha encontrada, o null si no hay ninguna en la lista.
 */
export function fechaConPedidos(fechas, desde, direccion) {
    const ordenadas = fechas.map((f) => f.fecha).sort()
    if (direccion > 0) return ordenadas.find((f) => f > desde) ?? null
    return ordenadas.reverse().find((f) => f < desde) ?? null
}

/** "2026-10-28" → "28/10". */
export function formatoCorto(texto) {
    return `${texto.slice(8)}/${texto.slice(5, 7)}`
}

/** "2026-10-28" → "miércoles 28 de octubre", para los lectores de pantalla. */
export function fechaLarga(texto) {
    const fecha = aFecha(texto)
    return `${DIAS[fecha.getDay()]} ${fecha.getDate()} de ${MESES[fecha.getMonth()]}`
}

/** "2026-10-28" → "Mié". */
export function diaCorto(texto) {
    return DIAS_CORTOS[aFecha(texto).getDay()]
}

/** "2026-10-28" → 28. */
export function numeroDelDia(texto) {
    return Number(texto.slice(8))
}

/**
 * Un momento que manda la API con hora y zona horaria ("2026-11-18T09:14:05.123-03:00") → "18/11 09:14".
 * Acá sí sirve new Date: el texto trae la zona horaria, así que no hay corrimiento de día.
 */
export function fechaHora(texto) {
    const fecha = new Date(texto)
    return `${dosCifras(fecha.getDate())}/${dosCifras(fecha.getMonth() + 1)} ${dosCifras(fecha.getHours())}:${dosCifras(fecha.getMinutes())}`
}

/**
 * Zona horaria del hospital. El servidor usa la misma (src/core/utils/hora_local.py): "hoy" y las
 * horas que se muestran son las de Buenos Aires, aunque el dispositivo tenga otra zona configurada.
 */
export const ZONA_HORARIA = 'America/Argentina/Buenos_Aires'

/**
 * La hora local del hospital de un momento ("2026-11-18T15:39:05+00:00") → "12:39", en 24 h.
 * Si no viene el momento, devuelve un texto vacío.
 */
export function horaLocal(texto) {
    if (!texto) return ''
    return new Date(texto).toLocaleTimeString('es-AR', {
        hour: '2-digit',
        minute: '2-digit',
        hourCycle: 'h23',
        timeZone: ZONA_HORARIA,
    })
}

/**
 * La fecha de hoy según el hospital, "AAAA-MM-DD". Es la que hay que mandarle a la API para pedir
 * datos de hoy: la API calcula "hoy" con la misma zona. (hoy() usa la del dispositivo.)
 */
export function hoyLocal() {
    return new Date().toLocaleDateString('en-CA', { timeZone: ZONA_HORARIA })
}
