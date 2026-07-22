<script setup>
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { separarHabilidad, formatearBrecha } from '../utils/formato'

const props = defineProps({
  candidato: { type: Object, required: true },
  esTop: { type: Boolean, default: false },
  seleccionado: { type: Boolean, default: false },
})

const emit = defineEmits(['eliminar', 'alternarPrometedor', 'toggleSelect', 'verDetalle'])

const { t, locale } = useI18n()

const MAX_CHIPS_VISIBLES = 4

const habilidadesDetectadasCompletas = computed(() => {
  return props.candidato.habilidades_detectadas[locale.value] || props.candidato.habilidades_detectadas.es
})
const habilidadesFaltantesCompletas = computed(() => {
  const lista = props.candidato.habilidades_faltantes[locale.value] || props.candidato.habilidades_faltantes.es
  return lista.map((h) => {
    const { base, detalle } = separarHabilidad(h)
    return { base, brecha: formatearBrecha(detalle) }
  })
})

const habilidadesDetectadas = computed(() => habilidadesDetectadasCompletas.value.slice(0, MAX_CHIPS_VISIBLES))
const detectadasRestantes = computed(() =>
  Math.max(0, habilidadesDetectadasCompletas.value.length - MAX_CHIPS_VISIBLES)
)

const habilidadesFaltantes = computed(() => habilidadesFaltantesCompletas.value.slice(0, MAX_CHIPS_VISIBLES))
const faltantesRestantes = computed(() =>
  Math.max(0, habilidadesFaltantesCompletas.value.length - MAX_CHIPS_VISIBLES)
)

const justificacionTexto = computed(() => {
  return props.candidato.justificacion[locale.value] || props.candidato.justificacion.es
})
const cobertura = computed(() => props.candidato.cobertura)
const colorPuntuacion = computed(() => {
  const p = props.candidato.puntuacion
  if (p <= 4) return 'low'
  if (p <= 7) return 'mid'
  return 'high'
})
</script>

<template>
  <div class="candidate-card" :class="{ selected: seleccionado }">
    <div class="card-header">
      <div class="score-circle" :class="colorPuntuacion">
        <div class="score-inline">
          <span class="score-num">{{ candidato.puntuacion }}</span>
          <span class="score-den">/10</span>
        </div>
      </div>
      <div class="header-derecha">
        <svg
          class="estrella"
          :class="{ marcada: candidato.prometedor }"
          viewBox="0 0 24 24"
          width="20"
          height="20"
          @click="emit('alternarPrometedor')"
        >
          <path
            d="M12 2.5l2.9 5.9 6.5.95-4.7 4.58 1.1 6.47L12 17.35l-5.8 3.05 1.1-6.47-4.7-4.58 6.5-.95z"
            :fill="candidato.prometedor ? 'currentColor' : 'none'"
            stroke="currentColor"
            stroke-width="1.8"
            stroke-linejoin="round"
          />
        </svg>
        <i class="ti ti-trash icono-borrar" @click="emit('eliminar')"></i>
        <input
          type="checkbox"
          class="row-checkbox"
          :checked="seleccionado"
          @click.stop="emit('toggleSelect')"
        />
      </div>
    </div>

    <div class="card-profile">
      <div class="card-name-row">
        <h3 class="card-name">{{ candidato.nombre }}</h3>
        <i v-if="esTop" class="ti ti-trophy top-icono" :title="t('panel.topMatch')"></i>
      </div>
      <span class="match-badge" :class="colorPuntuacion">
        {{ cobertura }}% Match
      </span>
    </div>

    <div class="card-tags-section">
      <div class="tag-group" v-if="habilidadesDetectadas.length">
        <span class="tag-group-title">{{ t('panel.meetsLabel') }}</span>
        <div class="tags-wrap">
          <span v-for="h in habilidadesDetectadas" :key="'d-' + h" class="m-tag ok">✓ {{ h }}</span>
          <span v-if="detectadasRestantes > 0" class="m-tag mas">+{{ detectadasRestantes }}</span>
        </div>
      </div>
      <div class="tag-group" v-if="habilidadesFaltantes.length">
        <span class="tag-group-title">{{ t('panel.lacksLabel') }}</span>
        <div class="tags-wrap">
          <span v-for="h in habilidadesFaltantes" :key="'f-' + h.base" class="m-tag fail">
            ✕ {{ h.base }}<span v-if="h.brecha" class="brecha-badge"> ({{ h.brecha }})</span>
          </span>
          <span v-if="faltantesRestantes > 0" class="m-tag mas">+{{ faltantesRestantes }}</span>
        </div>
      </div>
    </div>

    <p class="justificacion">{{ justificacionTexto }}</p>

    <div class="card-footer">
      <span class="ver-mas" @click="emit('verDetalle')">{{ t('panel.seeMore') }}</span>
    </div>
  </div>
</template>

<style scoped>
.candidate-card {
  background-color: var(--bg-surface);
  border-radius: 14px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-light);
  padding: 22px;
  display: flex;
  flex-direction: column;
  position: relative;
  transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.candidate-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-md);
}
.candidate-card.selected {
  border-color: var(--accent-blue);
  background-color: var(--accent-blue-light);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}
.score-circle {
  width: 58px;
  height: 58px;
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
  font-size: 17px;
  font-weight: 800;
  line-height: 1;
  color: var(--neo-border);
}
.score-den {
  font-size: 9px;
  font-weight: 700;
  opacity: 0.65;
  color: var(--neo-border);
}
.header-derecha {
  display: flex;
  align-items: center;
  gap: 12px;
}
.estrella {
  color: var(--text-placeholder);
  cursor: pointer;
  transition: color 0.15s, transform 0.15s;
}
.estrella:hover {
  color: var(--commercial-yellow);
  transform: scale(1.12);
}
.estrella.marcada {
  color: var(--commercial-yellow);
}
.icono-borrar {
  font-size: 17px;
  color: var(--text-placeholder);
  cursor: pointer;
  transition: color 0.15s, transform 0.15s;
}
.icono-borrar:hover {
  color: var(--danger);
  transform: scale(1.12);
}
.row-checkbox {
  width: 18px;
  height: 18px;
  accent-color: var(--accent-blue);
  cursor: pointer;
}
.card-profile {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.card-name-row {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.card-name {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  min-width: 0;
}
.top-icono {
  font-size: 15px;
  color: var(--commercial-yellow-text);
  flex-shrink: 0;
}
.match-badge {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 6px;
  letter-spacing: 0.01em;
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
.card-tags-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 14px;
}
.tag-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.tag-group-title {
  font-size: 10px;
  font-weight: 700;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.tags-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  max-height: 58px;
  overflow: hidden;
}
.m-tag {
  font-size: 12px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 6px;
  display: inline-flex;
  align-items: center;
  border: 1px solid;
  white-space: nowrap;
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
.m-tag.mas {
  background-color: var(--ui-flat);
  color: var(--text-secondary);
  border-color: var(--border-light);
}
.brecha-badge {
  font-weight: 800;
  opacity: 0.85;
}
.justificacion {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin: 0;
  flex-grow: 1;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.card-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding-top: 14px;
  margin-top: 12px;
  border-top: 1px solid var(--border-light);
}
.ver-mas {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--accent-blue);
  cursor: pointer;
  transition: opacity 0.15s;
}
.ver-mas:hover {
  opacity: 0.75;
}
</style>
