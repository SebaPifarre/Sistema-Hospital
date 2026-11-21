<script setup>
/**
 * Ficha de una persona en el retiro en curso.
 *
 * Arriba: avatar, nombre y DNI en grande (lo más destacado, legible a un brazo de
 * distancia), sector, menú y el botón para quitarla. Abajo: sus cuatro comidas del día.
 * La comida en curso es la única que se toca (para incluir o excluir a la persona del
 * retiro); las otras tres solo informan. Cada estado va con color, ícono y texto a la vez.
 * Si la comida en curso no se puede entregar, la ficha lo explica.
 */
import { computed } from 'vue'
import IconoLinea from '@/componentes/IconoLinea.vue'
import { horaLocal } from '@/utils/fechas'
import { formatoDni, iniciales } from '@/utils/formatos'
import { ESTADOS, estadoDeComida } from '../estados'
import EtiquetaMenu from './EtiquetaMenu.vue'

const props = defineProps({
  /** persona agrupada (ver agruparPorPersona). */
  persona: { type: Object, required: true },
  /** las cuatro comidas, con su idApi (el id del tipo de comida en la API). */
  comidas: { type: Array, required: true },
  /** id ('almuerzo'...) de la comida en curso. */
  comidaId: { type: String, required: true },
  /** si la persona entra en este retiro. */
  incluida: { type: Boolean, default: true },
  /** nombre del sector de la persona, si se conoce. */
  sector: { type: String, default: null },
  /** error de la última entrega que corresponde a esta persona (lo informa la API). */
  error: { type: String, default: '' },
  /** deshabilita los botones (sin conexión o enviando). */
  deshabilitado: { type: Boolean, default: false },
})

defineEmits(['quitar', 'alternar'])

const mosaicos = computed(() =>
  props.comidas.map((comida) => {
    const estado = estadoDeComida(props.persona, comida.idApi)
    const enCurso = comida.id === props.comidaId
    return {
      ...comida,
      estado,
      info: ESTADOS[estado],
      hora:
        estado === 'entregada' ? horaLocal(props.persona.comidas[comida.idApi]?.entregadaEn) : '',
      enCurso,
      tocable: enCurso && estado === 'pendiente',
    }
  }),
)
const actual = computed(() => mosaicos.value.find((m) => m.enCurso))
const menu = computed(() => props.persona.comidas[actual.value?.idApi]?.menu?.nombre ?? null)
const bloqueada = computed(() => actual.value?.estado !== 'pendiente')

/** Mensaje que explica por qué la comida en curso no se entrega a esta persona. */
const mensaje = computed(() => {
  const m = actual.value
  if (!m) return null
  const nombre = m.nombre.toLowerCase()
  if (m.estado === 'entregada') {
    return {
      tono: 'ambar',
      texto: `Ya retiró su ${nombre} hoy${m.hora ? ` a las ${m.hora}` : ''}. Cada comida se entrega una sola vez.`,
    }
  }
  if (m.estado === 'pendiente') return null
  // las otras comidas que sí tiene autorizadas, para que se vea qué le corresponde
  const tiene = mosaicos.value
    .filter((x) => x.estado === 'pendiente' || x.estado === 'entregada')
    .map((x) => x.nombre.toLowerCase())
  const resto = tiene.length ? ` Sí tiene autorizado: ${tiene.join(', ')}.` : ''
  if (m.estado === 'no-autorizada') {
    return {
      tono: 'rojo',
      texto: `El Servicio de Alimentación no autorizó el ${nombre} de hoy.${resto}`,
    }
  }
  if (m.estado === 'por-autorizar') {
    return {
      tono: 'ambar',
      texto: `El ${nombre} de hoy todavía está pendiente de autorización.${resto}`,
    }
  }
  const sinNada = mosaicos.value.every((x) => x.estado === 'sin-pedido')
  return {
    tono: 'rojo',
    texto: sinNada
      ? 'No tiene ninguna comida pedida para hoy.'
      : `No hay un pedido de ${nombre} para hoy.${resto}`,
  }
})
</script>

<template>
  <article class="ficha" :class="{ bloqueada }">
    <header class="arriba">
      <span class="avatar numeros" aria-hidden="true">{{ iniciales(persona) }}</span>
      <div class="identidad">
        <h3 class="nombre">{{ persona.nombre }} {{ persona.apellido }}</h3>
        <p class="dni numeros">
          DNI {{ formatoDni(persona.dni) }}<template v-if="sector"> · {{ sector }}</template>
        </p>
      </div>
      <EtiquetaMenu v-if="menu" :menu="menu" fuerte />
      <button
        type="button"
        class="quitar"
        :aria-label="`Quitar a ${persona.nombre} ${persona.apellido} del retiro`"
        :disabled="deshabilitado"
        @click="$emit('quitar')"
      >
        <IconoLinea nombre="cerrar" :tamano="22" />
      </button>
    </header>

    <ul class="mosaicos">
      <li v-for="m in mosaicos" :key="m.id">
        <component
          :is="m.tocable ? 'button' : 'div'"
          class="mosaico"
          :class="[
            `estado-${m.estado}`,
            { 'en-curso': m.enCurso, tocable: m.tocable, elegida: m.tocable && incluida },
          ]"
          :type="m.tocable ? 'button' : undefined"
          :role="m.tocable ? 'checkbox' : undefined"
          :aria-checked="m.tocable ? String(incluida) : undefined"
          :disabled="m.tocable ? deshabilitado : undefined"
          :aria-label="
            m.tocable
              ? `${m.nombre}, ${m.info.texto.toLowerCase()}: ${incluida ? 'se entrega' : 'no se entrega'} en este retiro`
              : undefined
          "
          @click="m.tocable && $emit('alternar')"
        >
          <span class="mosaico-nombre" :class="`comida-${m.id}`">
            <IconoLinea :nombre="m.icono" :tamano="20" />
            {{ m.nombre }}
          </span>
          <span class="mosaico-estado">
            <IconoLinea :nombre="m.info.icono" :tamano="16" />
            {{ m.info.texto }}
            <span v-if="m.hora" class="numeros">{{ m.hora }}</span>
          </span>
          <span v-if="m.tocable" class="casilla" aria-hidden="true">
            <IconoLinea v-if="incluida" nombre="check" :tamano="16" />
          </span>
        </component>
      </li>
    </ul>

    <p v-if="error" class="mensaje mensaje-rojo" role="alert">
      <IconoLinea nombre="alerta" :tamano="18" />
      <span><strong>No se pudo entregar:</strong> {{ error }}</span>
    </p>
    <p v-if="mensaje" class="mensaje" :class="`mensaje-${mensaje.tono}`" role="note">
      <IconoLinea :nombre="mensaje.tono === 'rojo' ? 'alerta' : 'reloj'" :tamano="18" />
      {{ mensaje.texto }}
    </p>
  </article>
</template>

<style scoped>
.ficha {
  display: grid;
  gap: 14px;
  padding: 16px 18px;
  background: var(--superficie);
  border: 1.5px solid var(--borde);
  border-radius: 18px;
  box-shadow: 0 6px 16px -12px rgb(22 61 80 / 45%);
}

.ficha.bloqueada {
  background: var(--superficie-suave);
}

.arriba {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  align-items: center;
}

.avatar {
  display: grid;
  flex: none;
  width: 64px;
  height: 64px;
  font-size: 21px;
  font-weight: 700;
  color: var(--texto);
  background: var(--celeste-fondo);
  border-radius: 50%;
  place-items: center;
}

.identidad {
  flex: 1 1 200px;
  min-width: 0;
}

.nombre {
  font-size: 23px;
  font-stretch: 112%;
  font-weight: 720;
  line-height: 1.15;
  overflow-wrap: anywhere;
}

.dni {
  margin: 3px 0 0;
  font-size: 14.5px;
  color: var(--texto-suave);
}

.quitar {
  display: grid;
  flex: none;
  width: 48px;
  height: 48px;
  color: var(--texto-suave);
  cursor: pointer;
  background: var(--superficie);
  border: 1.5px solid var(--borde-fuerte);
  border-radius: 12px;
  place-items: center;
}

.quitar:hover:not(:disabled) {
  background: var(--hundido);
}

.quitar:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.quitar:disabled {
  opacity: 0.45;
}

.mosaicos {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.mosaico {
  position: relative;
  display: grid;
  gap: 6px;
  align-content: start;
  width: 100%;
  min-height: 84px;
  padding: 10px 12px;
  font: inherit;
  color: var(--texto);
  text-align: left;
  background: var(--superficie);
  border: 1.5px solid var(--borde);
  border-radius: 14px;
}

.mosaico-nombre {
  display: flex;
  flex-wrap: wrap;
  gap: 0 6px;
  align-items: center;
  font-size: 13.5px;
  font-weight: 680;
}

/* en los mosaicos que se pueden tocar, el nombre deja lugar a la casilla de arriba a la derecha */
.tocable .mosaico-nombre {
  padding-right: 22px;
}

.comida-desayuno :deep(svg) {
  color: var(--desayuno);
}
.comida-almuerzo :deep(svg) {
  color: var(--almuerzo);
}
.comida-merienda :deep(svg) {
  color: var(--merienda);
}
.comida-cena :deep(svg) {
  color: var(--cena);
}

.mosaico-estado {
  display: flex;
  gap: 5px;
  align-items: center;
  font-size: 13.5px;
  font-weight: 640;
  line-height: 1.2;
}

.mosaico-estado :deep(svg) {
  flex: none;
}

.estado-pendiente .mosaico-estado {
  color: var(--datos);
}

.estado-entregada {
  background: linear-gradient(160deg, var(--autorizado-fondo), var(--superficie) 160%);
}

.estado-entregada .mosaico-estado {
  color: var(--autorizado);
}

.estado-no-autorizada,
.estado-por-autorizar,
.estado-sin-pedido {
  color: var(--texto-tenue);
  background: var(--superficie-suave);
  border-style: dashed;
}

.estado-no-autorizada .mosaico-estado,
.estado-por-autorizar .mosaico-estado,
.estado-sin-pedido .mosaico-estado {
  color: var(--texto-tenue);
}

.en-curso {
  border-width: 2px;
}

.tocable {
  cursor: pointer;
  touch-action: manipulation;
  border-color: var(--datos);
  background: linear-gradient(160deg, var(--celeste-fondo), var(--superficie));
}

.tocable:focus-visible {
  outline: none;
  box-shadow: var(--foco);
}

.tocable:disabled {
  opacity: 0.45;
  cursor: default;
}

.casilla {
  position: absolute;
  top: 6px;
  right: 6px;
  display: grid;
  width: 22px;
  height: 22px;
  color: var(--sobre-activo);
  background: var(--superficie);
  border: 1.8px solid var(--borde-fuerte);
  border-radius: 6px;
  place-items: center;
}

.elegida {
  color: #fff;
  background: var(--primario);
  border-color: var(--tinta);
}

.elegida .mosaico-nombre,
.elegida .mosaico-nombre :deep(svg),
.elegida .mosaico-estado {
  color: inherit;
}

.elegida .casilla {
  background: var(--activo);
  border-color: var(--activo);
}

.mensaje {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  margin: 0;
  padding: 11px 13px;
  font-size: 14.5px;
  font-weight: 560;
  border-radius: 12px;
}

.mensaje :deep(svg) {
  flex: none;
  margin-top: 1px;
}

.mensaje-ambar {
  color: var(--excepcion);
  background: var(--excepcion-fondo);
}

.mensaje-rojo {
  color: var(--rechazado);
  background: var(--rechazado-fondo);
}

@media (width <= 600px) {
  .mosaicos {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
