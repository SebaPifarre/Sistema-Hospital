import { longitud, requerido } from '@/utils/validaciones'

export const MOTIVO_MAXIMO = 500

export const reglasRechazo = {
    motivo_rechazo: [
        requerido('Escribí el motivo del rechazo'),
        longitud(1, MOTIVO_MAXIMO, `Hasta ${MOTIVO_MAXIMO} caracteres`),
    ],
}