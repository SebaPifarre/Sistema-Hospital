/**
 * Accesibilidad de diálogos y paneles del kiosco.
 *
 * Al abrirse lleva el foco adentro; Tab y Shift+Tab no salen del diálogo; Escape lo
 * cierra; y al cerrarse devuelve el foco al elemento que lo abrió.
 */
import { onBeforeUnmount, onMounted } from 'vue'

// diálogos abiertos, el último es el de arriba: solo ese atiende Tab y Escape
const abiertos = []

const FOCALIZABLES =
  'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

/**
 * @param {import('vue').Ref<HTMLElement|null>} contenedor - el elemento del diálogo.
 * @param {() => void} cerrar - se llama al apretar Escape.
 */
export function useDialogo(contenedor, cerrar) {
  let anterior = null

  function focalizables() {
    return [...(contenedor.value?.querySelectorAll(FOCALIZABLES) ?? [])]
  }

  function alTeclear(evento) {
    if (abiertos[abiertos.length - 1] !== contenedor) return
    if (evento.key === 'Escape') {
      evento.stopPropagation()
      cerrar()
      return
    }
    if (evento.key !== 'Tab') return
    const lista = focalizables()
    if (lista.length === 0) return
    const primero = lista[0]
    const ultimo = lista[lista.length - 1]
    if (evento.shiftKey && document.activeElement === primero) {
      evento.preventDefault()
      ultimo.focus()
    } else if (!evento.shiftKey && document.activeElement === ultimo) {
      evento.preventDefault()
      primero.focus()
    }
  }

  onMounted(() => {
    anterior = document.activeElement
    abiertos.push(contenedor)
    const inicial = contenedor.value?.querySelector('[data-foco-inicial]') ?? focalizables()[0]
    ;(inicial ?? contenedor.value)?.focus()
    document.addEventListener('keydown', alTeclear)
  })

  onBeforeUnmount(() => {
    document.removeEventListener('keydown', alTeclear)
    abiertos.splice(abiertos.indexOf(contenedor), 1)
    if (anterior instanceof HTMLElement) anterior.focus()
  })
}
