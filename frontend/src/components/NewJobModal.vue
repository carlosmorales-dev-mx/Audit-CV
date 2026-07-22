<script setup>
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { usePuestosStore } from '../stores/puestos'

const open = defineModel('open', { type: Boolean, required: true })
const props = defineProps({
  puestoEditar: { type: Object, default: null },
})

const { t } = useI18n()
const store = usePuestosStore()
const titulo = ref('')
const descripcion = ref('')
const guardando = ref(false)

watch(open, (estaAbierto) => {
  if (estaAbierto && props.puestoEditar) {
    titulo.value = props.puestoEditar.titulo
    descripcion.value = props.puestoEditar.descripcion
  } else if (estaAbierto) {
    titulo.value = ''
    descripcion.value = ''
  }
})

async function guardar() {
  if (!titulo.value.trim() || !descripcion.value.trim()) return

  guardando.value = true
  try {
    if (props.puestoEditar) {
      await store.actualizarPuesto(props.puestoEditar.id, titulo.value.trim(), descripcion.value.trim())
    } else {
      await store.agregarPuesto(titulo.value.trim(), descripcion.value.trim())
    }
    open.value = false
  } finally {
    guardando.value = false
  }
}

function cerrar() {
  open.value = false
}
</script>

<template>
  <Transition name="modal">
    <div v-if="open" class="overlay" @click.self="cerrar">
      <div class="modal">
        <button class="btn-cerrar" @click="cerrar">
          <i class="ti ti-x"></i>
        </button>

        <div class="modal-titulo-row">
          <i :class="puestoEditar ? 'ti ti-pencil' : 'ti ti-briefcase'" class="titulo-icono"></i>
          <h3>{{ puestoEditar ? t('modal.editTitle') : t('modal.newTitle') }}</h3>
        </div>

        <label>{{ t('modal.titleLabel') }}</label>
        <input v-model="titulo" type="text" :placeholder="t('modal.titlePlaceholder')" />

        <label>{{ t('modal.descLabel') }}</label>
        <textarea
          v-model="descripcion"
          rows="6"
          :placeholder="t('modal.descPlaceholder')"
        ></textarea>

        <div class="actions">
          <button class="btn-flat" @click="cerrar" :disabled="guardando">{{ t('modal.cancel') }}</button>
          <button class="btn-primary-neo" @click="guardar" :disabled="guardando">
            <span v-if="guardando" class="spinner-boton"></span>
            <span v-else>{{ puestoEditar ? t('modal.saveChanges') : t('modal.saveNew') }}</span>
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
  background: rgba(15, 23, 42, 0.45);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 20px;
}
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.15s ease;
}
.modal-enter-active .modal,
.modal-leave-active .modal {
  transition: transform 0.15s ease;
}
.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}
.modal-enter-from .modal,
.modal-leave-to .modal {
  transform: scale(0.96) translateY(6px);
}
.modal {
  width: min(420px, 100%);
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  border-radius: 18px;
  padding: 28px;
  box-shadow: 0 30px 70px -15px rgba(15, 23, 42, 0.3), 0 0 0 1px rgba(15, 23, 42, 0.02);
  display: flex;
  flex-direction: column;
  gap: 6px;
  position: relative;
}
.btn-cerrar {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: var(--ui-flat);
  border: 1px solid var(--border-light);
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.15s;
}
.btn-cerrar:hover {
  background-color: var(--detail-red-bg);
  border-color: var(--detail-red-border);
  color: var(--danger);
}
.modal-titulo-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding-right: 30px;
}
.titulo-icono {
  font-size: 19px;
  color: var(--accent-blue);
  flex-shrink: 0;
}
h3 {
  font-size: 20px;
  font-weight: 800;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}
label {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--text-header);
  margin-top: 10px;
}
input,
textarea {
  background-color: var(--bg-body);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-sm);
  padding: 11px 14px;
  font-size: 14px;
  font-weight: 500;
  font-family: var(--font-body);
  color: var(--text-primary);
  resize: vertical;
  transition: border-color 0.15s, box-shadow 0.15s;
}
input::placeholder,
textarea::placeholder {
  color: var(--text-placeholder);
}
input:focus,
textarea:focus {
  outline: none;
  border-color: var(--neo-border);
  background-color: var(--bg-surface);
  box-shadow: 0 0 0 1px var(--neo-border);
}
.actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}
.actions button {
  flex: 1;
  padding: 11px;
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  font-weight: 700;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
}
.actions button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
.btn-flat {
  background-color: var(--bg-surface);
  color: var(--text-primary);
  border: 1px solid var(--border-light);
  box-shadow: var(--shadow-sm);
}
.btn-flat:hover:not(:disabled) {
  border-color: var(--neo-border);
}
.btn-primary-neo {
  background-color: var(--accent-blue);
  color: white;
  border: 2px solid var(--neo-border);
  box-shadow: var(--shadow-neo);
}
.btn-primary-neo:hover:not(:disabled) {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0px var(--neo-border);
}
.btn-primary-neo:active:not(:disabled) {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0px var(--neo-border);
}
.spinner-boton {
  width: 15px;
  height: 15px;
  border: 2.5px solid rgba(255, 255, 255, 0.4);
  border-top-color: white;
  border-radius: 50%;
  animation: girar-boton 0.6s linear infinite;
}
@keyframes girar-boton {
  to {
    transform: rotate(360deg);
  }
}
</style>
