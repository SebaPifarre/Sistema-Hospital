<script setup>
    import { onMounted, ref } from 'vue'
    import CampoFormulario from '@/componentes/CampoFormulario.vue'
    import { useFormulario } from '@/composables/useFormulario'
    import { rechazarPedido } from '../servicio'
    import { MOTIVO_MAXIMO, reglasRechazo } from '../validaciones'

    const props = defineProps({
        pedidoId: { type: Number, required: true },
        titulo: { type: String, required: true },
    })
    const emit = defineEmits(['rechazado', 'volver', 'conflicto'])

    const { valores, errores, enviando, enviar } = useFormulario(
        { motivo_rechazo: '' },
        reglasRechazo,
    )

    const campoMotivo = ref(null)

    async function rechazar() {
        try {
            const ok = await enviar((datos) =>
                rechazarPedido(props.pedidoId, datos.motivo_rechazo.trim()),
            )
            if (ok) emit('rechazado')
        } catch (error) {
            if (error.status === 409) emit('conflicto')
        }
    }

    function volver() {
        if (!enviando.value) emit('volver')
    }

    onMounted(() => campoMotivo.value.focus())
</script>

<template>
    <div class="fondo-modal" @click.self="volver" @keydown.esc="volver">
        <div class="dialogo tarjeta" role="dialog" aria-modal="true" aria-labelledby="titulo-rechazo">
            <h2 id="titulo-rechazo">Rechazar el pedido</h2>
            <p class="subtitulo">{{ titulo }}</p>

            <form novalidate @submit.prevent="rechazar">
                <CampoFormulario
                    id="motivo_rechazo"
                    etiqueta="Motivo"
                    :error="errores.motivo_rechazo"
                    v-slot="{ aria }"
                >
                    <textarea
                        id="motivo_rechazo"
                        ref="campoMotivo"
                        v-model="valores.motivo_rechazo"
                        rows="4"
                        :maxlength="MOTIVO_MAXIMO"
                        v-bind="aria"
                    ></textarea>
                </CampoFormulario>
                <p class="contador">{{ valores.motivo_rechazo.length }} de {{ MOTIVO_MAXIMO }}</p>

                <div class="acciones">
                    <button
                        type="button"
                        class="boton boton-secundario"
                        :disabled="enviando"
                        @click="volver"
                    >
                        Volver
                    </button>
                    <button type="submit" class="boton boton-peligro" :disabled="enviando">
                        {{ enviando ? 'Rechazando…' : 'Rechazar pedido' }}
                    </button>
                </div>
            </form>
        </div>
    </div>
</template>

<style scoped>
.fondo-modal {
    position: fixed;
    inset: 0;
    z-index: 1000;
    display: grid;
    place-items: center;
    padding: 20px;
    background: rgb(13 42 71 / 55%);
}

.dialogo {
    width: min(100%, 480px);
    max-height: calc(100dvh - 40px);
    overflow-y: auto;
    padding: 24px;
}

.dialogo h2 {
    margin: 0;
    font-size: 1.2rem;
}

.subtitulo {
    margin: 4px 0 18px;
    color: var(--texto-suave);
}

.subtitulo::first-letter {
    text-transform: uppercase;
}

textarea {
    resize: vertical;
}

.contador {
    margin: 4px 0 0;
    font-size: 13px;
    text-align: right;
    color: var(--texto-suave);
}

.acciones {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 20px;
}

@media (max-width: 767px) {
    .fondo-modal {
        padding: 12px;
    }

    .dialogo {
        padding: 18px 16px;
    }

    .acciones .boton {
        flex: 1;
    }
}
</style>