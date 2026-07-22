<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { separarHabilidad, formatearBrecha } from '../utils/formato'

const props = defineProps({
  candidato: { type: Object, default: null },
})

const emit = defineEmits(['cerrar', 'alternarPrometedor', 'eliminar'])

const { t, locale } = useI18n()

const habilidadesDetectadas = computed(() => {
  if (!props.candidato) return []
  return props.candidato.habilidades_detectadas[locale.value] || props.candidato.habilidades_detectadas.es
})
const habilidadesFaltantes = computed(() => {
  if (!props.candidato) return []
  const lista = props.candidato.habilidades_faltantes[locale.value] || props.candidato.habilidades_faltantes.es
  return lista.map((h) => {
    const { base, detalle } = separarHabilidad(h)
    return { base, brecha: formatearBrecha(detalle) }
  })
})
const justificacionTexto = computed(() => {
  if (!props.candidato) return ''
  return props.candidato.justificacion[locale.value] || props.candidato.justificacion.es
})
const colorPuntuacion = computed(() => {
  if (!props.candidato) return 'mid'
  const p = props.candidato.puntuacion
  if (p <= 4) return 'low'
  if (p <= 7) return 'mid'
  return 'high'
})
const hayContacto = computed(() => {
  if (!props.candidato) return false
  return !!(props.candidato.correo || props.candidato.telefono || props.candidato.enlace)
})
</script>

<template>
  <Transition name="modal">
    <div v-if="candidato" class="overlay" @click.self="emit('cerrar')">
      <div class="modal">
        <button class="btn-cerrar" @click="emit('cerrar')">
          <i class="ti ti-x"></i>
        </button>

        <div class="modal-header">
          <div class="score-circle" :class="colorPuntuacion">
            <div class="score-inline">
              <span class="score-num">{{ candidato.puntuacion }}</span>
              <span class="score-den">/10</span>
            </div>
          </div>
          <div class="header-texto">
            <div class="nombre-row">
              <h2>{{ candidato.nombre }}</h2>
              <i v-if="candidato.esTop" class="ti ti-trophy top-icono" :title="t('panel.topMatch')"></i>
            </div>
            <span class="match-badge" :class="colorPuntuacion">
              {{ candidato.cobertura }}% Match
            </span>
          </div>
        </div>

        <div class="modal-body">
          <div class="seccion" v-if="hayContacto">
            <span class="seccion-titulo">{{ t('panel.contactLabel') }}</span>
            <div class="contacto-lista">
              <a v-if="candidato.correo" :href="`mailto:${candidato.correo}`" class="contacto-item">
                <i class="ti ti-mail"></i>{{ candidato.correo }}
              </a>
              <a v-if="candidato.telefono" :href="`tel:${candidato.telefono}`" class="contacto-item">
                <i class="ti ti-phone"></i>{{ candidato.telefono }}
              </a>
              <a v-if="candidato.enlace" :href="candidato.enlace" target="_blank" rel="noopener" class="contacto-item">
                <i class="ti ti-link"></i>{{ candidato.enlace }}
              </a>
            </div>
          </div>

          <div class="seccion" v-if="habilidadesDetectadas.length">
            <span class="seccion-titulo">{{ t('panel.meetsLabel') }}</span>
            <div class="tags-wrap">
              <span v-for="h in habilidadesDetectadas" :key="'d-' + h" class="m-tag ok">✓ {{ h }}</span>
            </div>
          </div>

          <div class="seccion" v-if="habilidadesFaltantes.length">
            <span class="seccion-titulo">{{ t('panel.lacksLabel') }}</span>
            <div class="tags-wrap">
              <span v-for="h in habilidadesFaltantes" :key="'f-' + h.base" class="m-tag fail">
                ✕ {{ h.base }}<span v-if="h.brecha" class="brecha-badge"> ({{ h.brecha }})</span>
              </span>
            </div>
          </div>

          <div class="seccion">
            <span class="seccion-titulo">{{ t('panel.justificationLabel') }}</span>
            <p class="justificacion-completa">{{ justificacionTexto }}</p>
          </div>
        </div>

        <div class="modal-footer">
          <button class="btn-flat" @click="emit('alternarPrometedor')">
            <svg
              class="estrella-footer"
              :class="{ marcada: candidato.prometedor }"
              viewBox="0 0 24 24"
              width="16"
              height="16"
            >
              <path
                d="M12 2.5l2.9 5.9 6.5.95-4.7 4.58 1.1 6.47L12 17.35l-5.8 3.05 1.1-6.47-4.7-4.58 6.5-.95z"
                :fill="candidato.prometedor ? 'currentColor' : 'none'"
                stroke="currentColor"
                stroke-width="1.8"
                stroke-linejoin="round"
              />
            </svg>
            {{ candidato.prometedor ? t('panel.unmarkPromising') : t('panel.markPromisingSingle') }}
          </button>
          <button class="btn-danger" @click="emit('eliminar')">
            <i class="ti ti-trash"></i>{{ t('delete.confirm') }}
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
}
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.18s ease;
}
.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform 0.18s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-from .modal,
.modal-leave-to .modal {
  transform: scale(0.96) translateY(8px);
}
.modal {
  width: min(560px, 100%);
  max-height: 85vh;
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  border-radius: 18px;
  box-shadow: 0 30px 70px -15px rgba(15, 23, 42, 0.3), 0 0 0 1px rgba(15, 23, 42, 0.02);
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}
.btn-cerrar {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: var(--ui-flat);
  border: 1px solid var(--border-light);
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 15px;
  transition: all 0.15s;
  z-index: 2;
}
.btn-cerrar:hover {
  background-color: var(--detail-red-bg);
  border-color: var(--detail-red-border);
  color: var(--danger);
}
.modal-header {
  display: flex;
  align-items: center;
  gap: 18px;
  padding: 28px 60px 20px 28px;
  border-bottom: 1px solid var(--border-light);
  flex-shrink: 0;
}
.score-circle {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid var(--neo-border);
  box-shadow: 3px 3px 0px var(--neo-border);
  flex-shrink: 0;
  overflow: hidden;
}
.score-circle.high {
  background-color: var(--detail-green-bg);
}
.score-circle.mid {
  background-color: var(--commercial-yellow-bg);
}
.score-circle.low {
  background-color: var(--detail-red-bg);
}
.score-inline {
  display: flex;
  align-items: baseline;
  gap: 1px;
  white-space: nowrap;
}
.score-num {
  font-size: 19px;
  font-weight: 800;
  color: var(--neo-border);
}
.score-den {
  font-size: 10px;
  font-weight: 700;
  opacity: 0.65;
  color: var(--neo-border);
}
.header-texto {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}
.nombre-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.nombre-row h2 {
  font-size: 19px;
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -0.01em;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.top-icono {
  font-size: 16px;
  color: var(--commercial-yellow-text);
  flex-shrink: 0;
}
.match-badge {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  font-size: 11.5px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 6px;
}
.match-badge.high {
  background-color: #ecfdf5;
  color: #047857;
}
.match-badge.mid {
  background-color: #fefce8;
  color: #a16207;
}
.match-badge.low {
  background-color: #fef2f2;
  color: #b91c1c;
}
.modal-body {
  padding: 24px 28px;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.seccion {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.seccion-titulo {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
.contacto-lista {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.contacto-item {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--accent-blue);
  text-decoration: none;
  background-color: var(--accent-blue-light);
  border: 1px solid var(--accent-blue-border);
  border-radius: 10px;
  padding: 9px 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: filter 0.15s;
}
.contacto-item:hover {
  filter: brightness(0.97);
}
.contacto-item i {
  font-size: 15px;
  flex-shrink: 0;
}
.tags-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}
.m-tag {
  font-size: 12.5px;
  font-weight: 700;
  padding: 5px 11px;
  border-radius: 7px;
  display: inline-flex;
  align-items: center;
  border: 1px solid;
}
.m-tag.ok {
  background-color: var(--detail-green-bg);
  color: #15803d;
  border-color: var(--detail-green-border);
}
.m-tag.fail {
  background-color: var(--detail-red-bg);
  color: var(--detail-red);
  border-color: var(--detail-red-border);
}
.brecha-badge {
  font-weight: 800;
  opacity: 0.85;
}
.justificacion-completa {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.65;
}
.modal-footer {
  display: flex;
  gap: 10px;
  padding: 18px 28px;
  border-top: 1px solid var(--border-light);
  flex-shrink: 0;
}
.modal-footer button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  padding: 11px;
  border-radius: 10px;
  font-size: 13.5px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s;
}
.btn-flat {
  background-color: var(--bg-surface);
  color: var(--text-primary);
  border: 1px solid var(--border-light);
}
.btn-flat:hover {
  border-color: var(--commercial-yellow);
  background-color: var(--commercial-yellow-bg);
}
.estrella-footer {
  color: var(--text-placeholder);
}
.estrella-footer.marcada {
  color: var(--commercial-yellow);
}
.btn-danger {
  background-color: var(--bg-surface);
  color: var(--danger);
  border: 1px solid var(--detail-red-border);
}
.btn-danger:hover {
  background-color: var(--detail-red-bg);
}

@media (max-width: 600px) {
  .modal-header {
    padding: 24px 50px 18px 20px;
  }
  .modal-body {
    padding: 20px;
  }
  .modal-footer {
    padding: 16px 20px;
    flex-direction: column;
  }
}
</style>
