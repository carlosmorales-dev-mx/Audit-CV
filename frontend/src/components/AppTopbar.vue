<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useI18n } from 'vue-i18n'
import { useUiStore } from '../stores/ui'

const { locale, t } = useI18n()
const ui = useUiStore()

const inputBusqueda = ref(null)
const enfocado = ref(false)

function cambiarIdioma(nuevoIdioma) {
  locale.value = nuevoIdioma
  localStorage.setItem('audit-cv-idioma', nuevoIdioma)
}

function manejarAtajo(evento) {
  const esAtajo = (evento.metaKey || evento.ctrlKey) && evento.key.toLowerCase() === 'k'
  if (esAtajo) {
    evento.preventDefault()
    inputBusqueda.value?.focus()
  }
  if (evento.key === 'Escape' && document.activeElement === inputBusqueda.value) {
    inputBusqueda.value.blur()
  }
}

onMounted(() => {
  window.addEventListener('keydown', manejarAtajo)
})
onUnmounted(() => {
  window.removeEventListener('keydown', manejarAtajo)
})
</script>

<template>
  <header class="topbar">
    <button class="btn-hamburguesa" @click="ui.alternarSidebar">
      <i class="ti ti-menu-2"></i>
    </button>

    <div class="search-container" :class="{ enfocado }">
      <svg
        class="search-icon"
        width="16"
        height="16"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        stroke-width="2"
      >
        <circle cx="11" cy="11" r="8"></circle>
        <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
      </svg>

      <input
        ref="inputBusqueda"
        type="text"
        class="search-input"
        v-model="ui.busqueda"
        :placeholder="t('panel.searchPlaceholder')"
        @focus="enfocado = true"
        @blur="enfocado = false"
      />

      <Transition name="pop">
        <span v-if="ui.busqueda && ui.resultadosBusqueda !== null" class="result-count">
          {{ ui.resultadosBusqueda }}
        </span>
      </Transition>

      <Transition name="pop">
        <i v-if="ui.busqueda" class="ti ti-x limpiar-busqueda" @click="ui.busqueda = ''"></i>
      </Transition>

      <span v-if="!ui.busqueda && !enfocado" class="shortcut-hint">
        <kbd>⌘</kbd><kbd>K</kbd>
      </span>
    </div>

    <div class="topbar-actions">
      <div class="view-controls">
        <button class="view-btn" :class="{ active: !ui.vistaLista }" @click="ui.vistaLista = false">
          {{ t('panel.gridView') }}
        </button>
        <button class="view-btn" :class="{ active: ui.vistaLista }" @click="ui.vistaLista = true">
          {{ t('panel.listView') }}
        </button>
      </div>

      <div class="lang-toggle">
        <span :class="{ active: locale === 'es' }" @click="cambiarIdioma('es')">ES</span>
        <span :class="{ active: locale === 'en' }" @click="cambiarIdioma('en')">EN</span>
      </div>
    </div>
  </header>
</template>

<style scoped>
.topbar {
  height: 68px;
  background-color: var(--bg-surface);
  border-bottom: 1px solid var(--border-light);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
  gap: 16px;
}
.btn-hamburguesa {
  display: none;
  background: var(--ui-flat);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  width: 38px;
  height: 38px;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  color: var(--text-primary);
  cursor: pointer;
  flex-shrink: 0;
}
.search-container {
  display: flex;
  align-items: center;
  background-color: var(--bg-body);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  padding: 8px 12px;
  width: 380px;
  gap: 8px;
  transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
}
.search-container.enfocado {
  border-color: var(--accent-blue);
  background-color: var(--bg-surface);
  box-shadow: 0 0 0 3px var(--accent-blue-light);
}
.search-icon {
  color: var(--text-placeholder);
  flex-shrink: 0;
  transition: color 0.2s ease, transform 0.2s ease;
}
.search-container.enfocado .search-icon {
  color: var(--accent-blue);
  transform: scale(1.08);
}
.search-input {
  border: none;
  background: transparent;
  outline: none;
  width: 100%;
  font-size: 13px;
  color: var(--text-primary);
  font-family: var(--font-body);
}
.result-count {
  flex-shrink: 0;
  background-color: var(--accent-blue-light);
  color: var(--accent-blue);
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: var(--radius-pill);
  min-width: 18px;
  text-align: center;
}
.limpiar-busqueda {
  font-size: 14px;
  color: var(--text-placeholder);
  cursor: pointer;
  flex-shrink: 0;
  transition: color 0.15s;
}
.limpiar-busqueda:hover {
  color: var(--text-primary);
}
.pop-enter-active,
.pop-leave-active {
  transition: opacity 0.15s ease, transform 0.15s ease;
}
.pop-enter-from,
.pop-leave-to {
  opacity: 0;
  transform: scale(0.6);
}
.shortcut-hint {
  display: flex;
  gap: 3px;
  flex-shrink: 0;
}
.shortcut-hint kbd {
  font-family: var(--font-body);
  font-size: 10px;
  font-weight: 700;
  color: var(--text-placeholder);
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  border-radius: 4px;
  padding: 2px 5px;
  line-height: 1.3;
}
.topbar-actions {
  display: flex;
  align-items: center;
  gap: 14px;
  flex-shrink: 0;
}
.view-controls,
.lang-toggle {
  display: flex;
  background-color: var(--bg-body);
  border-radius: var(--radius-sm);
  padding: 3px;
  border: 1px solid var(--border-light);
}
.view-btn,
.lang-toggle span {
  background: transparent;
  border: none;
  padding: 5px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  transition: all 0.2s;
}
.view-btn.active {
  background-color: var(--bg-surface);
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}
.lang-toggle span.active {
  background-color: var(--neo-border);
  color: white;
}

@media (max-width: 768px) {
  .btn-hamburguesa {
    display: flex;
  }
  .search-container {
    width: auto;
    flex: 1;
  }
  .view-controls {
    display: none;
  }
  .shortcut-hint {
    display: none;
  }
}
@media (max-width: 480px) {
  .topbar {
    padding: 0 14px;
  }
}
</style>
