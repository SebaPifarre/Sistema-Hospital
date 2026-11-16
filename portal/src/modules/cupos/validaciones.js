import { validarCampo, requeridoSi, enteroEntre } from '@/utils/validaciones'

function reglasCupo(cupo) {
    return [
        requeridoSi(() => cupo.id_cupo !== null, 'Un cupo cargado no puede quedar sin valor'),
        enteroEntre(1,9999, 'Tiene que ser un numero entre 1 y 9999'),
    ]
}

/**
 * Valida las cantidades escritas en la fila de un sector.
 *
 * @param {object} sector - fila de la tabla, con sus cupos.
 * @param {object} valores - lo escrito en cada input: { id_tipo_comida: cantidad }.
 * @returns {object} los errores por comida: { id_tipo_comida: 'mensaje' }; vacío si está todo bien.
 */
export function validarCuposDelSector(sector, valores) {
  const errores = {}
  for (const cupo of sector.cupos) {
    const error = validarCampo(valores[cupo.id_tipo_comida], reglasCupo(cupo))
    if (error) errores[cupo.id_tipo_comida] = error
  }
  return errores
}