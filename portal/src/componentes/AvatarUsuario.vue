<script setup>
/**
 * Avatar de un usuario, generado con blobatar (https://blobatar.dev).
 *
 * Blobatar dibuja una figura a partir de un texto: el mismo texto da siempre la
 * misma figura, así cada usuario tiene su avatar sin subir una foto. Se genera en
 * el navegador con la librería: no se llama a ningún servicio externo, así que el
 * email no sale del portal.
 *
 * Se usa el email como semilla porque no cambia aunque se corrija el nombre.
 *
 * @example
 * <AvatarUsuario :semilla="email" :nombre="`${nombre} ${apellido}`" :tamano="32" />
 */
import { Blobatar } from '@blobatar/vue'
import 'blobatar/motion.css' // sin este CSS la animación (prop animar) no se ve

defineProps({
  /** Texto del que sale la figura (el email del usuario). */
  semilla: { type: String, required: true },
  /** Nombre que se lee en los lectores de pantalla. Vacío si el nombre ya está escrito al lado. */
  nombre: { type: String, default: '' },
  /** Ancho y alto en píxeles. */
  tamano: { type: Number, default: 32 },
  /** "hover": se mueve al pasar el mouse; "always": siempre; false: quieto. */
  animar: { type: [String, Boolean], default: false },
})
</script>

<template>
  <span class="avatar-usuario" :style="{ width: `${tamano}px`, height: `${tamano}px` }">
    <Blobatar
      :name="semilla"
      :size="tamano"
      :animate="animar"
      :alt="nombre"
      :aria-hidden="nombre ? undefined : 'true'"
    />
  </span>
</template>

<style scoped>
.avatar-usuario {
  display: inline-grid;
  place-items: center;
  flex: none;
  overflow: hidden;
  border-radius: 50%;
  background: var(--superficie-suave);
}

.avatar-usuario :deep(img),
.avatar-usuario :deep(svg) {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
