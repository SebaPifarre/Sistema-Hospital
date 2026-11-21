import { fecha, longitud, noAnteriorA, noPasada, requerido } from '@/utils/validaciones'

export const MOTIVO_MAXIMO = 500

export const reglasRechazo = {
    motivo_rechazo: [
        requerido('Escribí el motivo del rechazo'),
        longitud(1, MOTIVO_MAXIMO, `Hasta ${MOTIVO_MAXIMO} caracteres`),
    ],
}

export const reglasResidentes = {
    fecha_inicio: [requerido('Elegí desde qué día'), fecha(), noPasada()],
    fecha_fin: [
        requerido('Elegí hasta qué día'),
        fecha(),
        noAnteriorA('fecha_inicio', 'Tiene que ser igual o posterior a «Desde»'),
    ],
}
