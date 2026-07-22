<script setup>
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { usePuestosStore } from '../stores/puestos'
import { useUiStore } from '../stores/ui'
import { descargarCSV, filaCandidatoCSV, encabezadosCSV } from '../utils/csv'
import ConfirmModal from './ConfirmModal.vue'
import NewJobModal from './NewJobModal.vue'

const store = usePuestosStore()
const ui = useUiStore()
const { locale } = useI18n()

const puestoAEliminar = ref(null)
const puestoAEditar = ref(null)
const mostrarModalPuesto = ref(false)

async function confirmarEliminarPuesto() {
  await store.eliminarPuesto(puestoAEliminar.value.id)
  puestoAEliminar.value = null
}

function abrirCrear() {
  puestoAEditar.value = null
  mostrarModalPuesto.value = true
}

function abrirEditar(puesto) {
  puestoAEditar.value = puesto
  mostrarModalPuesto.value = true
}

function seleccionarYCerrar(puestoId) {
  store.seleccionarPuesto(puestoId)
  ui.cerrarSidebar()
}

function exportarFavoritos() {
  const filas = store.prometedores.map((c) => filaCandidatoCSV(c, locale.value, true))
  descargarCSV(encabezadosCSV(true), filas, 'audit-cv_prometedores.csv')
}
</script>

<template>
  <div v-if="ui.sidebarAbierto" class="overlay-movil" @click="ui.cerrarSidebar"></div>

  <aside class="sidebar" :class="{ abierta: ui.sidebarAbierto }">
    <button class="btn-cerrar-movil" @click="ui.cerrarSidebar">
      <i class="ti ti-x"></i>
    </button>

    <div class="brand-container">
      <svg class="brand-logo-svg" viewBox="0 0 100 100" width="38" height="38">
        <circle cx="50" cy="50" r="46" fill="#EFF6FF" stroke="#0F172A" stroke-width="5"/>
        <g transform="translate(2, 1)">
          <rect x="27" y="18" width="42" height="58" rx="8" fill="#FFFFFF" stroke="#0F172A" stroke-width="4.5"/>
          <rect x="33" y="26" width="13" height="9" rx="2.5" fill="#F472B6" stroke="#0F172A" stroke-width="3"/>
          <rect x="49" y="26" width="13" height="9" rx="2.5" fill="#60A5FA" stroke="#0F172A" stroke-width="3"/>
          <line x1="33" y1="43" x2="63" y2="43" stroke="#CBD5E1" stroke-width="3" stroke-linecap="round"/>
          <line x1="33" y1="50" x2="54" y2="50" stroke="#CBD5E1" stroke-width="3" stroke-linecap="round"/>
          <circle cx="40" cy="61" r="3.2" fill="#0F172A"/>
          <circle cx="56" cy="61" r="3.2" fill="#0F172A"/>
          <circle cx="41.2" cy="59.8" r="1.2" fill="#FFFFFF"/>
          <circle cx="57.2" cy="59.8" r="1.2" fill="#FFFFFF"/>
          <path d="M45 65 Q48 69 51 65" stroke="#0F172A" stroke-width="2.8" stroke-linecap="round" fill="none"/>
        </g>
      </svg>
      <div class="logo-text">
        <span class="word-1">Audit</span>
        <span class="word-2">CV</span>
      </div>
    </div>

    <button class="btn-add" @click="abrirCrear">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
        <line x1="12" y1="5" x2="12" y2="19"></line>
        <line x1="5" y1="12" x2="19" y2="12"></line>
      </svg>
      {{ $t('nav.newJob') }}
    </button>

    <div class="sidebar-content">
      <div class="nav-section">
        <div class="section-title">{{ $t('nav.activeJobs') }}</div>

        <div v-if="!store.puestos.length" class="vacio-lista">{{ $t('nav.noJobsYet') }}</div>

        <div
          v-for="puesto in store.puestos"
          :key="puesto.id"
          class="nav-item"
          :class="{ active: puesto.id === store.puestoActivoId }"
          @click="seleccionarYCerrar(puesto.id)"
        >
          <div class="nav-item-left">
            <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path>
              <polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline>
              <line x1="12" y1="22.08" x2="12" y2="12"></line>
            </svg>
            <span class="nav-item-titulo">{{ puesto.titulo }}</span>
          </div>
          <div class="nav-item-derecha">
            <span class="badge">{{ puesto.candidatos.length }}</span>
            <div class="item-acciones">
              <i class="ti ti-pencil" @click.stop="abrirEditar(puesto)"></i>
              <i class="ti ti-trash icono-peligro" @click.stop="puestoAEliminar = puesto"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="nav-section">
        <div class="section-title seccion-con-accion">
          <span>⭐ {{ $t('nav.promising') }}</span>
          <button
            v-if="store.prometedores.length"
            class="btn-export-mini"
            @click="exportarFavoritos"
            title="Exportar prometedores a CSV"
          >
            <i class="ti ti-download"></i>
          </button>
        </div>

        <div v-if="!store.prometedores.length" class="vacio-lista">{{ $t('nav.noPromisingYet') }}</div>

        <div v-for="candidato in store.prometedores" :key="candidato.id" class="nav-item starred">
          <div class="nav-item-left">
            <svg class="nav-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
              <polyline points="14 2 14 8 20 8"></polyline>
            </svg>
            <span class="nav-item-titulo">{{ candidato.nombre }}</span>
          </div>
          <svg
            class="quitar-estrella"
            viewBox="0 0 24 24"
            width="16"
            height="16"
            @click="store.alternarPrometedor(candidato.puesto_id, candidato.id)"
          >
            <path
              d="M12 2.5l2.9 5.9 6.5.95-4.7 4.58 1.1 6.47L12 17.35l-5.8 3.05 1.1-6.47-4.7-4.58 6.5-.95z"
              fill="currentColor"
            />
          </svg>
        </div>
      </div>
    </div>
  </aside>

  <ConfirmModal
    :open="puestoAEliminar !== null"
    :title="`${$t('delete.confirm')} — ${puestoAEliminar?.titulo}`"
    :message="$t('delete.candidateBody')"
    @confirm="confirmarEliminarPuesto"
    @cancel="puestoAEliminar = null"
  />

  <NewJobModal v-model:open="mostrarModalPuesto" :puesto-editar="puestoAEditar" />
</template>

<style scoped>
.sidebar {
  width: 280px;
  background-color: var(--bg-surface);
  border-right: 1px solid var(--border-light);
  display: flex;
  flex-direction: column;
  padding: 24px 20px;
  box-shadow: var(--shadow-sidebar);
  z-index: 10;
  flex-shrink: 0;
}
.btn-cerrar-movil {
  display: none;
}
.overlay-movil {
  display: none;
}
.brand-container {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 32px;
  padding-left: 4px;
}
.brand-logo-svg {
  flex-shrink: 0;
  transform: rotate(-3deg);
  transition: transform 0.2s ease;
}
.brand-container:hover .brand-logo-svg {
  transform: rotate(3deg) scale(1.05);
}
.logo-text {
  font-size: 22px;
  letter-spacing: -0.04em;
  display: flex;
  gap: 5px;
  line-height: 1;
}
.word-1 {
  font-weight: 900;
  color: var(--text-primary);
}
.word-2 {
  font-weight: 800;
  color: var(--accent-blue);
}
.btn-add {
  width: 100%;
  background-color: var(--bg-surface);
  border: 2px dashed #cbd5e1;
  color: var(--text-primary);
  padding: 11px;
  border-radius: var(--radius-md);
  font-weight: 600;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.btn-add:hover {
  border-style: solid;
  border-color: var(--neo-border);
  box-shadow: var(--shadow-neo-sm);
  transform: translateY(-2px);
  color: var(--accent-blue);
}
.sidebar-content {
  flex: 1;
  overflow-y: auto;
}
.nav-section {
  margin-bottom: 24px;
}
.section-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-placeholder);
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 10px;
  padding: 0 8px;
}
.seccion-con-accion {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.btn-export-mini {
  background: var(--ui-flat);
  border: 1px solid var(--border-light);
  border-radius: 6px;
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 0.15s;
}
.btn-export-mini:hover {
  background-color: var(--accent-blue-light);
  border-color: var(--accent-blue-border);
  color: var(--accent-blue);
}
.btn-export-mini i {
  font-size: 12px;
}
.vacio-lista {
  font-size: 12.5px;
  color: var(--text-placeholder);
  padding: 8px;
  font-weight: 500;
}
.nav-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 12px;
  border-radius: var(--radius-md);
  margin-bottom: 4px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  transition: all 0.15s ease;
}
.nav-item-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.nav-item-titulo {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.nav-icon {
  opacity: 0.6;
  transition: all 0.15s ease;
  flex-shrink: 0;
}
.nav-item:hover {
  background-color: #f8fafc;
  color: var(--text-primary);
}
.nav-item:hover .nav-icon {
  opacity: 1;
  transform: scale(1.05);
}
.nav-item.active {
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  font-weight: 600;
}
.nav-item.active .nav-icon {
  opacity: 1;
  color: var(--accent-blue);
}
.nav-item-derecha {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}
.badge {
  background-color: var(--ui-flat);
  color: var(--text-secondary);
  font-size: 11px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: var(--radius-pill);
}
.nav-item.active .badge {
  background-color: var(--accent-blue);
  color: white;
}
.item-acciones {
  display: flex;
  gap: 7px;
  opacity: 0;
  transition: opacity 0.15s;
}
.nav-item:hover .item-acciones,
.nav-item.active .item-acciones {
  opacity: 1;
}
.item-acciones i {
  font-size: 14px;
  color: var(--text-secondary);
  transition: color 0.15s;
}
.item-acciones i:hover.icono-peligro {
  color: var(--danger);
}
.item-acciones i:hover:not(.icono-peligro) {
  color: var(--accent-blue);
}
.nav-item.starred {
  color: var(--commercial-yellow-text);
  border-left: 3px solid var(--commercial-yellow);
  border-radius: 2px 10px 10px 2px;
  padding-left: 9px;
  background-color: var(--commercial-yellow-bg);
}
.nav-item.starred:hover {
  filter: brightness(0.98);
}
.quitar-estrella {
  color: var(--commercial-yellow);
  cursor: pointer;
  flex-shrink: 0;
  transition: transform 0.12s;
}
.quitar-estrella:hover {
  transform: scale(1.2);
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    width: min(300px, 82vw);
    z-index: 200;
    transform: translateX(-100%);
    transition: transform 0.22s ease;
    padding-top: 60px;
  }
  .sidebar.abierta {
    transform: translateX(0);
  }
  .btn-cerrar-movil {
    display: flex;
    position: absolute;
    top: 14px;
    right: 14px;
    width: 34px;
    height: 34px;
    align-items: center;
    justify-content: center;
    background: var(--ui-flat);
    border: 1px solid var(--border-light);
    border-radius: var(--radius-sm);
    font-size: 16px;
    color: var(--text-primary);
    cursor: pointer;
  }
  .overlay-movil {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.4);
    z-index: 150;
  }
}
</style>
