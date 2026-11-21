/**
 * Estado de un formulario: valores, errores por campo y envío en curso.
 *
 * Es lo único que importa una vista con formulario (junto con las reglas de
 * @/utils/validaciones y el componente CampoFormulario). Valida antes de enviar,
 * no deja enviar dos veces mientras espera a la API y pone junto al campo los 400
 * que la API informa con "campo". El resto de los errores los muestra el cliente
 * HTTP, como en cualquier request.
 *
 * Convenciones:
 * - Las claves de los valores son las mismas que las del JSON de la API, así un
 *   error con "campo" cae solo en su lugar.
 * - El id de cada input es el nombre de su campo (id="dni" para valores.dni): con
 *   eso se pone el foco en el primer campo con error.
 *
 * Ver el ejemplo completo en GUIA-CLIENTE.md, sección "Formularios".
 */
import { nextTick, reactive, ref, watch } from 'vue'
import { validarCampo } from '@/utils/validaciones'

/**
 * Crea el estado de un formulario.
 *
 * @example
 * const { valores, errores, enviando, enviar } = useFormulario(
 *   { dni: '' },
 *   { dni: [requerido('Ingresá el DNI'), dni()] },
 * )
 *
 * @param {object} iniciales - valores iniciales de cada campo.
 * @param {Object<string, Function[]>} [reglas={}] - por campo, la lista de reglas.
 * @param {{ reglasGenerales?: Function[] }} [opciones] - reglas sobre el formulario
 *   entero, cada una (valores) => mensaje | null. Se evalúan cuando todos los campos
 *   están bien y su error va en errores.general.
 * @returns {{
 *   valores: object,
 *   errores: import('vue').Ref<Object<string, string>>,
 *   enviando: import('vue').Ref<boolean>,
 *   enviar: (accion: (datos: object) => Promise<*>) => Promise<boolean>,
 *   validar: (campo: string) => boolean,
 *   cargar: (datos: object) => void
 * }} valores (para v-model), errores por campo (y "general"), enviando, y las
 *   funciones enviar, validar y cargar.
 */
export function useFormulario(iniciales, reglas = {}, { reglasGenerales = [] } = {}) {
  const valores = reactive({ ...iniciales })
  const errores = ref({})
  const enviando = ref(false)
  let yaIntentoEnviar = false // antes del primer envío no se marcan errores mientras el usuario escribe

  /**
   * Valida un solo campo y actualiza su error. Sirve para validar mientras se
   * escribe (por ejemplo, el DNI del kiosco).
   *
   * @param {string} campo - nombre del campo.
   * @returns {boolean} true si el campo es válido.
   */
  function validar(campo) {
    const mensaje = validarCampo(valores[campo], reglas[campo] ?? [], valores)
    const nuevos = { ...errores.value }
    if (mensaje) nuevos[campo] = mensaje
    else delete nuevos[campo]
    errores.value = nuevos
    return !mensaje
  }

  /**
   * Valida todos los campos y, si están bien, las reglas generales. Reemplaza los
   * errores que hubiera (también los que vinieron de la API).
   *
   * @returns {boolean} true si se puede enviar.
   */
  function validarTodo() {
    const nuevos = {}
    for (const [campo, reglasDelCampo] of Object.entries(reglas)) {
      const mensaje = validarCampo(valores[campo], reglasDelCampo, valores)
      if (mensaje) nuevos[campo] = mensaje
    }
    if (Object.keys(nuevos).length === 0) {
      const general = reglasGenerales.map((regla) => regla(valores)).find(Boolean)
      if (general) nuevos.general = general
    }
    errores.value = nuevos
    return Object.keys(nuevos).length === 0
  }

  /**
   * Pone el foco en el primer campo con error, para que el usuario vea qué corregir
   * (y para que un lector de pantalla lo anuncie).
   */
  async function enfocarPrimerError() {
    await nextTick()
    const campo = Object.keys(errores.value).find((c) => c !== 'general')
    if (campo) document.getElementById(campo)?.focus()
  }

  /**
   * Valida y, si está todo bien, ejecuta la acción (la llamada al servicio).
   *
   * Mientras la acción está en curso, enviando queda en true (para deshabilitar el
   * botón) y otro enviar no hace nada. Un 400 con "campo" se muestra junto a ese
   * campo, o en errores.general si el formulario no tiene ese campo.
   *
   * @param {(datos: object) => Promise<*>} accion - recibe una copia de los valores.
   * @returns {Promise<boolean>} true si se envió bien; false si hubo errores para
   *   mostrar en el formulario (o si ya había un envío en curso).
   * @throws {{status: number, detalle: string, campo: string|null, errores: string[]|null}} los errores que
   *   no son de un campo (409, 403, 404...), para que la vista recargue si hace
   *   falta. El cliente HTTP ya los mostró en un aviso.
   */
  async function enviar(accion) {
    if (enviando.value) return false // doble clic o Enter repetido antes de que se deshabilite el botón
    yaIntentoEnviar = true
    if (!validarTodo()) {
      enfocarPrimerError()
      return false
    }

    enviando.value = true
    try {
      await accion({ ...valores })
      return true
    } catch (e) {
      if (e?.status !== 400 || !e.campo) throw e
      // 400 de un campo: el cliente HTTP no mostró aviso porque lo muestra el formulario
      const campo = e.campo in valores ? e.campo : 'general'
      errores.value = { ...errores.value, [campo]: e.detalle }
      enfocarPrimerError()
      return false
    } finally {
      enviando.value = false
    }
  }

  /**
   * Reemplaza los valores (por ejemplo, con los datos del registro al editar) y
   * limpia los errores. Los campos que no vienen en datos vuelven a su valor inicial.
   *
   * @param {object} datos - valores nuevos; se ignoran las claves que no son campos.
   */
  function cargar(datos) {
    for (const campo of Object.keys(iniciales)) valores[campo] = datos[campo] ?? iniciales[campo]
    errores.value = {}
    yaIntentoEnviar = false
  }

  // después del primer intento de envío, los errores se actualizan mientras el usuario corrige.
  // Se valida todo (no solo el campo que cambió) por las reglas que dependen de otro campo
  watch(
    valores,
    () => {
      if (yaIntentoEnviar) validarTodo()
    },
    { deep: true },
  )

  return { valores, errores, enviando, enviar, validar, cargar }
}
