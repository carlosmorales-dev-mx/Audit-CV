<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { usePuestosStore } from '../stores/puestos'
import { useUiStore } from '../stores/ui'
import ConfirmModal from './ConfirmModal.vue'
import CandidateCard from './CandidateCard.vue'
import CandidateListRow from './CandidateListRow.vue'
import CandidateDetailModal from './CandidateDetailModal.vue'
import { descargarCSV, filaCandidatoCSV, encabezadosCSV } from '../utils/csv'
import { separarHabilidad } from '../utils/formato'

const store = usePuestosStore()
const ui = useUiStore()
const { t, locale } = useI18n()

const candidatoAEliminar = ref(null)
const candidatoEnDetalle = ref(null)
const inputArchivo = ref(null)
const analizando = ref(false)
const errorAnalisis = ref('')
const arrastrando = ref(false)
const seleccionados = ref(new Set())
const mostrarConfirmarEliminarLote = ref(false)

const mostrarFiltros = ref(false)
const filtroRangos = ref({ low: true, mid: true, high: true })
const filtroSoloPrometedores = ref(false)

const puesto = computed(() => store.puestoActivo)
const candidatos = computed(() => store.candidatosDelPuestoActivo)

function colorPuntuacion(puntuacion) {
  if (puntuacion <= 4) return 'low'
  if (puntuacion <= 7) return 'mid'
  return 'high'
}

function coincideBusqueda(c, termino) {
  const palabras = termino.split(/\s+/).filter(Boolean)
  const detectadas = c.habilidades_detectadas[locale.value] || c.habilidades_detectadas.es
  const faltantesCrudas = c.habilidades_faltantes[locale.value] || c.habilidades_faltantes.es
  const faltantesBase = faltantesCrudas.map((h) => separarHabilidad(h).base)
  const camposTexto = [c.nombre, ...detectadas, ...faltantesBase].map((t) => t.toLowerCase())

  return palabras.every((palabra) => camposTexto.some((campo) => campo.includes(palabra)))
}

const candidatosFiltrados = computed(() => {
  const termino = ui.busqueda.trim().toLowerCase()
  return candidatos.value
    .filter((c) => {
      const rango = colorPuntuacion(c.puntuacion)
      const pasaRango = filtroRangos.value[rango]
      const pasaPrometedor = !filtroSoloPrometedores.value || c.prometedor
      const pasaBusqueda = !termino || coincideBusqueda(c, termino)
      return pasaRango && pasaPrometedor && pasaBusqueda
    })
    .sort((a, b) => b.puntuacion - a.puntuacion)
})

const hayFiltrosActivos = computed(() => {
  return (
    !filtroRangos.value.high ||
    !filtroRangos.value.mid ||
    !filtroRangos.value.low ||
    filtroSoloPrometedores.value
  )
})

function limpiarFiltros() {
  filtroRangos.value = { low: true, mid: true, high: true }
  filtroSoloPrometedores.value = false
}

const candidatosSeleccionadosObjetos = computed(() =>
  candidatosFiltrados.value.filter((c) => seleccionados.value.has(c.id))
)

function estaSeleccionado(id) {
  return seleccionados.value.has(id)
}

function alternarSeleccion(id) {
  const nuevo = new Set(seleccionados.value)
  if (nuevo.has(id)) nuevo.delete(id)
  else nuevo.add(id)
  seleccionados.value = nuevo
}

function seleccionarTodos() {
  if (seleccionados.value.size === candidatosFiltrados.value.length && candidatosFiltrados.value.length > 0) {
    seleccionados.value = new Set()
  } else {
    seleccionados.value = new Set(candidatosFiltrados.value.map((c) => c.id))
  }
}

function limpiarSeleccion() {
  seleccionados.value = new Set()
}

async function marcarSeleccionadosPrometedores() {
  for (const c of candidatosSeleccionadosObjetos.value) {
    if (!c.prometedor) {
      await store.alternarPrometedor(puesto.value.id, c.id)
    }
  }
  limpiarSeleccion()
}

async function confirmarEliminarLote() {
  for (const c of candidatosSeleccionadosObjetos.value) {
    await store.eliminarCandidato(puesto.value.id, c.id)
  }
  mostrarConfirmarEliminarLote.value = false
  limpiarSeleccion()
}

function exportarCSV() {
  const haySeleccion = seleccionados.value.size > 0
  const lista = haySeleccion ? candidatosSeleccionadosObjetos.value : candidatosFiltrados.value
  const sufijo = haySeleccion ? 'seleccion' : 'candidatos'
  const nombreBase = (puesto.value?.titulo || 'audit-cv').replace(/\s+/g, '_')
  const filas = lista.map((c) => filaCandidatoCSV(c, locale.value))
  descargarCSV(encabezadosCSV(), filas, `${nombreBase}_${sufijo}.csv`)
}

const textoExportar = computed(() => {
  return seleccionados.value.size > 0
    ? `${t('panel.exportSelection')} (${seleccionados.value.size})`
    : t('panel.exportCsv')
})

function abrirDetalle(candidato, esTop) {
  candidatoEnDetalle.value = { ...candidato, esTop }
}
function cerrarDetalle() {
  candidatoEnDetalle.value = null
}
async function alternarPrometedorDesdeDetalle() {
  await store.alternarPrometedor(puesto.value.id, candidatoEnDetalle.value.id)
  candidatoEnDetalle.value = { ...candidatoEnDetalle.value, prometedor: !candidatoEnDetalle.value.prometedor }
}
function eliminarDesdeDetalle() {
  candidatoAEliminar.value = candidatoEnDetalle.value
  cerrarDetalle()
}

async function confirmarEliminarCandidato() {
  await store.eliminarCandidato(puesto.value.id, candidatoAEliminar.value.id)
  candidatoAEliminar.value = null
}

function abrirSelectorArchivo() {
  errorAnalisis.value = ''
  inputArchivo.value.click()
}

function onArchivoSeleccionado(evento) {
  const archivo = evento.target.files[0]
  if (archivo) procesarArchivo(archivo)
  evento.target.value = ''
}

function onDrop(evento) {
  arrastrando.value = false
  const archivo = evento.dataTransfer.files[0]
  if (archivo) procesarArchivo(archivo)
}

async function procesarArchivo(archivo) {
  if (archivo.type !== 'application/pdf') {
    errorAnalisis.value = t('panel.fileMustBePdf')
    return
  }

  analizando.value = true
  errorAnalisis.value = ''

  try {
    await store.agregarCandidato(puesto.value.id, archivo)
  } catch (err) {
    errorAnalisis.value = err.response?.data?.detail || t('panel.analyzeError')
  } finally {
    analizando.value = false
  }
}
</script>

<template>
  <main class="content-area" v-if="puesto">
    <div class="page-header">
      <div class="page-title">
        <div class="title-wrapper">
          <div class="title-icon">
            <i class="ti ti-briefcase"></i>
          </div>
          <h1>{{ puesto.titulo }}</h1>
        </div>
        <p v-if="candidatos.length">
          <i class="ti ti-users"></i>
          {{ t('panel.candidateCount', candidatos.length) }} • {{ t('panel.sortedByScore') }}
        </p>
        <p v-else>{{ $t('panel.noCandidates') }}</p>
      </div>

      <div class="header-actions" v-if="candidatos.length">
        <div class="filtro-wrapper">
          <button class="btn-secondary" :class="{ activo: hayFiltrosActivos }" @click="mostrarFiltros = !mostrarFiltros">
            <i class="ti ti-adjustments-horizontal"></i>{{ $t('panel.filter') }}
          </button>

          <Transition name="popover">
            <div v-if="mostrarFiltros" class="popover-filtro">
              <div class="filtro-titulo">{{ t('panel.filterScore') }}</div>
              <label class="filtro-opcion">
                <input type="checkbox" v-model="filtroRangos.high" />
                <span class="dot alta"></span> {{ t('panel.scoreHigh') }}
              </label>
              <label class="filtro-opcion">
                <input type="checkbox" v-model="filtroRangos.mid" />
                <span class="dot media"></span> {{ t('panel.scoreMid') }}
              </label>
              <label class="filtro-opcion">
                <input type="checkbox" v-model="filtroRangos.low" />
                <span class="dot baja"></span> {{ t('panel.scoreLow') }}
              </label>

              <div class="filtro-titulo con-margen">
                <label class="filtro-opcion">
                  <input type="checkbox" v-model="filtroSoloPrometedores" />
                  ⭐ {{ t('panel.onlyPromising') }}
                </label>
              </div>

              <div class="filtro-limpiar" @click="limpiarFiltros">{{ t('panel.clearFilters') }}</div>
            </div>
          </Transition>
        </div>

        <button class="btn-accent" @click="abrirSelectorArchivo" :disabled="analizando">
          <i class="ti ti-cloud-upload"></i>{{ $t('panel.analyzeCv') }}
        </button>

        <button class="btn-export" @click="exportarCSV">
          <i class="ti ti-download"></i>{{ textoExportar }}
        </button>
      </div>
    </div>

    <Transition name="fade">
      <p v-if="errorAnalisis" class="mensaje-error">{{ errorAnalisis }}</p>
    </Transition>

    <Transition name="fade">
      <div v-if="analizando && candidatos.length" class="banner-analizando">
        <div class="spinner-chico"></div>
        <span>{{ $t('panel.analyzingNew') }}</span>
      </div>
    </Transition>

    <div
      v-if="!candidatos.length"
      class="dropzone"
      :class="{ activa: arrastrando }"
      @dragover.prevent="arrastrando = true"
      @dragleave.prevent="arrastrando = false"
      @drop.prevent="onDrop"
      @click="abrirSelectorArchivo"
    >
      <div v-if="analizando" class="dropzone-cargando">
        <div class="spinner"></div>
        <p>{{ $t('panel.analyzing') }}</p>
      </div>
      <template v-else>
        <div class="dropzone-icon"><i class="ti ti-cloud-upload"></i></div>
        <h3>{{ $t('empty.title') }}</h3>
        <p>{{ $t('empty.subtitle') }}</p>
        <button class="btn-accent" @click.stop="abrirSelectorArchivo">
          <i class="ti ti-upload"></i>{{ $t('empty.chooseFile') }}
        </button>
      </template>
    </div>

    <template v-else>
      <div class="toolbar-seleccion">
        <label class="check-todos">
          <input
            type="checkbox"
            :checked="candidatosFiltrados.length > 0 && seleccionados.size === candidatosFiltrados.length"
            @change="seleccionarTodos"
          />
          {{ t('panel.selectAll') }}
        </label>

        <Transition name="fade">
          <div v-if="seleccionados.size" class="bulk-bar">
            <span class="bulk-count">{{ t('panel.selectedCount', seleccionados.size) }}</span>
            <button class="bulk-btn" @click="seleccionarTodos">
              <i class="ti ti-select-all"></i>{{ t('panel.selectAll') }}
            </button>
            <button class="bulk-btn" @click="marcarSeleccionadosPrometedores">
              <i class="ti ti-star"></i>{{ t('panel.markPromising') }}
            </button>
            <button class="bulk-btn danger" @click="mostrarConfirmarEliminarLote = true">
              <i class="ti ti-trash"></i>{{ t('panel.deleteSelected') }}
            </button>
            <button class="bulk-btn ghost" @click="limpiarSeleccion">
              {{ t('panel.cancelSelection') }}
            </button>
          </div>
        </Transition>
      </div>

      <div v-if="!candidatosFiltrados.length" class="sin-resultados">
        <i class="ti ti-filter-x"></i>
        <p>{{ t('panel.noFilterResults') }}</p>
        <span @click="limpiarFiltros">{{ t('panel.clearFilters') }}</span>
      </div>

      <TransitionGroup v-else-if="!ui.vistaLista" name="tarjeta-anim" tag="div" class="grid-view-container">
        <CandidateCard
          v-for="(c, index) in candidatosFiltrados"
          :key="c.id"
          :candidato="c"
          :es-top="index === 0 && candidatosFiltrados.length > 1"
          :seleccionado="estaSeleccionado(c.id)"
          @eliminar="candidatoAEliminar = c"
          @alternar-prometedor="store.alternarPrometedor(puesto.id, c.id)"
          @toggle-select="alternarSeleccion(c.id)"
          @ver-detalle="abrirDetalle(c, index === 0 && candidatosFiltrados.length > 1)"
        />
      </TransitionGroup>

      <div v-else class="list-card">
        <div class="list-header grid-layout-header">
          <div>
            <input
              type="checkbox"
              class="row-checkbox"
              :checked="candidatosFiltrados.length > 0 && seleccionados.size === candidatosFiltrados.length"
              @change="seleccionarTodos"
            />
          </div>
          <div>Score</div>
          <div>Candidato</div>
          <div>Cumple</div>
          <div>Falta</div>
          <div style="text-align: center">Acción</div>
        </div>
        <CandidateListRow
          v-for="(c, index) in candidatosFiltrados"
          :key="c.id"
          :candidato="c"
          :es-top="index === 0 && candidatosFiltrados.length > 1"
          :seleccionado="estaSeleccionado(c.id)"
          @eliminar="candidatoAEliminar = c"
          @alternar-prometedor="store.alternarPrometedor(puesto.id, c.id)"
          @toggle-select="alternarSeleccion(c.id)"
          @ver-detalle="abrirDetalle(c, index === 0 && candidatosFiltrados.length > 1)"
        />
      </div>
    </template>

    <input
      ref="inputArchivo"
      type="file"
      accept="application/pdf"
      style="display: none"
      @change="onArchivoSeleccionado"
    />
  </main>

  <main class="content-area content-vacio" v-else>
    <div class="empty-icon">
      <i class="ti ti-radar-2"></i>
    </div>
    <h3>{{ t('panel.emptyStateTitle') }}</h3>
    <p>{{ t('panel.emptyStateSubtitle') }}</p>
  </main>

  <CandidateDetailModal
    :candidato="candidatoEnDetalle"
    @cerrar="cerrarDetalle"
    @alternar-prometedor="alternarPrometedorDesdeDetalle"
    @eliminar="eliminarDesdeDetalle"
  />

  <ConfirmModal
    :open="candidatoAEliminar !== null"
    :title="$t('delete.candidateTitle', { name: candidatoAEliminar?.nombre })"
    :message="$t('delete.candidateBody')"
    @confirm="confirmarEliminarCandidato"
    @cancel="candidatoAEliminar = null"
  />

  <ConfirmModal
    :open="mostrarConfirmarEliminarLote"
    :title="t('panel.deleteSelectedTitle', { count: seleccionados.size })"
    :message="t('panel.deleteSelectedBody')"
    @confirm="confirmarEliminarLote"
    @cancel="mostrarConfirmarEliminarLote = false"
  />
</template>

<style scoped>
.content-area {
  padding: 32px 40px;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
}
.content-vacio {
  align-items: center;
  justify-content: center;
  gap: 6px;
}
.empty-icon {
  width: 68px;
  height: 68px;
  border-radius: var(--radius-lg);
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  border: 1px solid var(--accent-blue-border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
  margin-bottom: 18px;
}
.content-vacio h3 {
  font-size: 23px;
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}
.content-vacio p {
  font-size: 14.5px;
  color: var(--text-secondary);
  max-width: 320px;
  text-align: center;
  line-height: 1.6;
  margin-top: 6px;
}
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 26px;
  flex-wrap: wrap;
  gap: 14px;
  flex-shrink: 0;
}
.title-wrapper {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 8px;
}
.title-icon {
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  width: 42px;
  height: 42px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1px solid var(--accent-blue-border);
  font-size: 19px;
}
.page-title h1 {
  margin: 0;
  font-size: 29px;
  font-weight: 800;
  letter-spacing: -0.02em;
}
.page-title p {
  margin: 0;
  color: var(--text-secondary);
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.header-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.btn-secondary {
  display: flex;
  align-items: center;
  gap: 7px;
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  padding: 9px 16px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: all 0.2s;
}
.btn-secondary:hover {
  border-color: var(--neo-border);
  color: var(--text-primary);
}
.btn-secondary.activo {
  background-color: var(--accent-blue-light);
  border-color: var(--accent-blue-border);
  color: var(--accent-blue);
}
.btn-accent {
  display: flex;
  align-items: center;
  gap: 7px;
  background-color: var(--accent-blue);
  color: white;
  border: none;
  padding: 9px 18px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: filter 0.15s;
}
.btn-accent:hover:not(:disabled) {
  filter: brightness(1.08);
}
.btn-accent:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.btn-export {
  display: flex;
  align-items: center;
  gap: 7px;
  background-color: var(--bg-surface);
  color: var(--text-primary);
  border: 1px solid var(--border-light);
  padding: 9px 18px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: var(--shadow-sm);
  transition: all 0.2s;
}
.btn-export:hover {
  border-color: var(--accent-blue);
  color: var(--accent-blue);
  background-color: var(--accent-blue-light);
}
.filtro-wrapper {
  position: relative;
}
.popover-filtro {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  width: 210px;
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  padding: 15px;
  box-shadow: var(--shadow-modal);
  z-index: 20;
}
.popover-enter-active,
.popover-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.popover-enter-from,
.popover-leave-to {
  opacity: 0;
  transform: translateY(-6px) scale(0.98);
}
.filtro-titulo {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--text-header);
  margin-bottom: 9px;
}
.filtro-titulo.con-margen {
  margin-top: 15px;
  padding-top: 13px;
  border-top: 1px solid var(--border-light);
}
.filtro-opcion {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  padding: 6px 0;
  cursor: pointer;
}
.filtro-opcion input {
  accent-color: var(--accent-blue);
  width: 15px;
  height: 15px;
}
.dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  flex-shrink: 0;
}
.dot.alta {
  background-color: var(--detail-green);
}
.dot.media {
  background-color: var(--commercial-yellow);
}
.dot.baja {
  background-color: var(--detail-red);
}
.filtro-limpiar {
  font-size: 12px;
  color: var(--accent-blue);
  font-weight: 700;
  text-align: center;
  margin-top: 13px;
  cursor: pointer;
}
.mensaje-error {
  background-color: var(--detail-red-bg);
  color: var(--detail-red);
  border: 1px solid var(--detail-red-border);
  font-size: 13px;
  font-weight: 600;
  padding: 10px 14px;
  border-radius: var(--radius-sm);
  margin-bottom: 15px;
  flex-shrink: 0;
}
.banner-analizando {
  display: flex;
  align-items: center;
  gap: 10px;
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  border: 1px solid var(--accent-blue-border);
  font-size: 13px;
  font-weight: 600;
  padding: 10px 14px;
  border-radius: var(--radius-sm);
  margin-bottom: 15px;
  flex-shrink: 0;
}
.spinner-chico {
  width: 15px;
  height: 15px;
  border: 2.5px solid var(--accent-blue-light);
  border-top-color: var(--accent-blue);
  border-radius: 50%;
  animation: girar 0.7s linear infinite;
  flex-shrink: 0;
}
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
.dropzone {
  background-color: var(--bg-surface);
  border: 2px dashed var(--border-light);
  border-radius: var(--radius-lg);
  text-align: center;
  transition: border-color 0.2s, background 0.2s;
  flex: 1;
  width: 100%;
  min-height: 320px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}
.dropzone.activa {
  border-color: var(--accent-blue);
  background-color: var(--accent-blue-light);
}
.dropzone-icon {
  width: 76px;
  height: 76px;
  border-radius: var(--radius-lg);
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  font-size: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
}
.dropzone h3 {
  font-size: 21px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 7px;
}
.dropzone p {
  font-size: 14.5px;
  color: var(--text-secondary);
  margin-bottom: 22px;
}
.dropzone button {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 14px;
  font-weight: 700;
  color: white;
  background-color: var(--accent-blue);
  border: none;
  padding: 12px 24px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: filter 0.15s, transform 0.15s;
}
.dropzone button:hover {
  filter: brightness(1.08);
  transform: translateY(-1px);
}
.dropzone-cargando {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
  color: var(--accent-blue);
  font-size: 14px;
  font-weight: 700;
}
.spinner {
  width: 34px;
  height: 34px;
  border: 4px solid var(--accent-blue-light);
  border-top-color: var(--accent-blue);
  border-radius: 50%;
  animation: girar 0.7s linear infinite;
}
@keyframes girar {
  to {
    transform: rotate(360deg);
  }
}
.toolbar-seleccion {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
  flex-wrap: wrap;
  gap: 10px;
  flex-shrink: 0;
}
.check-todos {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text-secondary);
  cursor: pointer;
}
.check-todos input {
  width: 15px;
  height: 15px;
  accent-color: var(--accent-blue);
  cursor: pointer;
}
.bulk-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  background-color: var(--text-primary);
  padding: 8px 14px;
  border-radius: var(--radius-pill);
  flex-wrap: wrap;
}
.bulk-count {
  color: white;
  font-size: 12.5px;
  font-weight: 700;
  padding-right: 6px;
  border-right: 1px solid rgba(255, 255, 255, 0.25);
}
.bulk-btn {
  display: flex;
  align-items: center;
  gap: 5px;
  background: rgba(255, 255, 255, 0.12);
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.15s;
}
.bulk-btn:hover {
  background: rgba(255, 255, 255, 0.22);
}
.bulk-btn.danger:hover {
  background: var(--danger);
}
.bulk-btn.ghost {
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.35);
}
.bulk-btn.ghost:hover {
  background: rgba(255, 255, 255, 0.18);
  border-color: rgba(255, 255, 255, 0.55);
}
.sin-resultados {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  color: var(--text-secondary);
  gap: 9px;
  font-weight: 600;
  padding: 60px 0;
}
.sin-resultados i {
  font-size: 30px;
}
.sin-resultados p {
  font-size: 14px;
}
.sin-resultados span {
  font-size: 13px;
  color: var(--accent-blue);
  font-weight: 700;
  cursor: pointer;
}
.grid-view-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
  gap: 18px;
  align-content: start;
}
.tarjeta-anim-enter-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.tarjeta-anim-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
  position: absolute;
}
.tarjeta-anim-enter-from {
  opacity: 0;
  transform: scale(0.94);
}
.tarjeta-anim-leave-to {
  opacity: 0;
  transform: scale(0.94);
}
.tarjeta-anim-move {
  transition: transform 0.2s ease;
}
.list-card {
  background-color: var(--bg-surface);
  border-radius: 12px;
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  overflow: hidden;
}
.grid-layout-header {
  display: grid;
  grid-template-columns: 40px 90px 240px 1.1fr 1.1fr 100px;
  gap: 16px;
  padding: 14px 24px;
  background-color: #f8fafc;
  border-bottom: 1px solid var(--border-light);
  font-size: 11px;
  font-weight: 700;
  color: var(--text-header);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  align-items: center;
}
.row-checkbox {
  width: 18px;
  height: 18px;
  accent-color: var(--accent-blue);
  cursor: pointer;
}

@media (max-width: 768px) {
  .content-area {
    padding: 18px 16px;
  }
  .page-title h1 {
    font-size: 22px;
  }
  .header-actions {
    width: 100%;
  }
  .header-actions button {
    flex: 1;
    justify-content: center;
  }
  .grid-view-container {
    grid-template-columns: 1fr;
    gap: 14px;
  }
  .popover-filtro {
    right: auto;
    left: 0;
    width: min(210px, 80vw);
  }
  .grid-layout-header {
    display: none;
  }
  .list-card :deep(.grid-layout) {
    grid-template-columns: 1fr;
  }
  .dropzone {
    min-height: 260px;
  }
}
</style>
