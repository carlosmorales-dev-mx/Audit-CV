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

const habilidadesDetectadas = computed(() => {
  return props.candidato.habilidades_detectadas[locale.value] || props.candidato.habilidades_detectadas.es
})
const habilidadesFaltantes = computed(() => {
  const lista = props.candidato.habilidades_faltantes[locale.value] || props.candidato.habilidades_faltantes.es
  return lista.map((h) => {
    const { base, detalle } = separarHabilidad(h)
    return { base, brecha: formatearBrecha(detalle) }
  })
})
const justificacionTexto = computed(() => {
  return props.candidato.justificacion[locale.value] || props.candidato.justificacion.es
})
const colorPuntuacion = computed(() => {
  const p = props.candidato.puntuacion
  if (p <= 4) return 'low'
  if (p <= 7) return 'mid'
  return 'high'
})
</script>

<template>
  <div class="list-row grid-layout" :class="{ selected: seleccionado }">
    <div>
      <input type="checkbox" class="row-checkbox" :checked="seleccionado" @click.stop="emit('toggleSelect')" />
    </div>
    <div>
      <div class="score-circle" :class="colorPuntuacion">
        <div class="score-inline">
          <span class="score-num">{{ candidato.puntuacion }}</span>
          <span class="score-den">/10</span>
        </div>
      </div>
    </div>
    <div class="candidate-info-cell">
      <div class="c-name-row">
        <span class="c-name">{{ candidato.nombre }}</span>
        <i v-if="esTop" class="ti ti-trophy top-icono" :title="t('panel.topMatch')"></i>
      </div>
      <span class="match-badge" :class="colorPuntuacion">{{ candidato.cobertura }}% Match</span>
      <div class="c-desc">{{ justificacionTexto }}</div>
    </div>
    <div class="tags-wrap">
      <span v-for="h in habilidadesDetectadas" :key="'d-' + h" class="m-tag ok">✓ {{ h }}</span>
    </div>
    <div class="tags-wrap">
      <span v-for="h in habilidadesFaltantes" :key="'f-' + h.base" class="m-tag fail">
        ✕ {{ h.base }}<span v-if="h.brecha" class="brecha-badge"> ({{ h.brecha }})</span>
      </span>
    </div>
    <div class="action-cell">
      <button class="btn-link" @click="emit('verDetalle')" title="Ver detalle">
        <i class="ti ti-eye"></i>
      </button>
      <button class="btn-link" @click="emit('alternarPrometedor')">
        <i class="ti ti-star" :class="{ marcada: candidato.prometedor }"></i>
      </button>
      <button class="btn-link danger" @click="emit('eliminar')">
        <i class="ti ti-trash"></i>
      </button>
    </div>
  </div>
</template>

<style scoped>
.grid-layout {
  display: grid;
  grid-template-columns: 40px 90px 240px 1.1fr 1.1fr 100px;
  gap: 16px;
  padding: 14px 24px;
  align-items: center;
}
.list-row {
  border-bottom: 1px solid var(--border-light);
  transition: background-color 0.15s ease;
}
.list-row:hover {
  background-color: #f8fafc;
}
.list-row.selected {
  background-color: var(--accent-blue-light);
}
.list-row:last-child {
  border-bottom: none;
}
.row-checkbox {
  width: 18px;
  height: 18px;
  accent-color: var(--accent-blue);
  cursor: pointer;
}
.score-circle {
  width: 46px;
  height: 46px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2.5px solid var(--neo-border);
  box-shadow: 2px 2px 0px var(--neo-border);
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
  font-size: 14px;
  font-weight: 800;
  line-height: 1;
  color: var(--neo-border);
}
.score-den {
  font-size: 8px;
  font-weight: 700;
  opacity: 0.65;
  color: var(--neo-border);
}
.candidate-info-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
}
.c-name-row {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
}
.c-name {
  font-weight: 700;
  font-size: 14px;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.top-icono {
  font-size: 14px;
  color: var(--commercial-yellow-text);
  flex-shrink: 0;
}
.match-badge {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 6px;
  letter-spacing: 0.02em;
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
.c-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tags-wrap {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.m-tag {
  font-size: 11px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 6px;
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
.action-cell {
  display: flex;
  justify-content: center;
  gap: 6px;
}
.btn-link {
  background: transparent;
  border: 1px solid transparent;
  color: var(--accent-blue);
  cursor: pointer;
  padding: 6px 10px;
  border-radius: 8px;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
}
.btn-link:hover {
  background-color: var(--accent-blue-light);
  border-color: var(--accent-blue-border);
  transform: translateY(-1px);
}
.btn-link.danger {
  color: var(--danger);
}
.btn-link.danger:hover {
  background-color: var(--detail-red-bg);
  border-color: var(--detail-red-border);
}
.btn-link i {
  font-size: 15px;
}
.btn-link i.marcada {
  color: var(--commercial-yellow);
}
</style>