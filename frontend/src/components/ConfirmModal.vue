<script setup>
defineProps({
  open: { type: Boolean, required: true },
  title: { type: String, required: true },
  message: { type: String, required: true },
})

const emit = defineEmits(['confirm', 'cancel'])
</script>

<template>
  <Transition name="modal">
    <div v-if="open" class="overlay" @click.self="emit('cancel')">
      <div class="modal">
        <div class="icon-warning">
          <div class="icon-ring"></div>
          <i class="ti ti-alert-triangle"></i>
        </div>
        <h3>{{ title }}</h3>
        <p>{{ message }}</p>
        <div class="actions">
          <button class="btn-flat" @click="emit('cancel')">{{ $t('delete.cancel') }}</button>
          <button class="btn-danger-neo" @click="emit('confirm')">{{ $t('delete.confirm') }}</button>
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
  width: min(370px, 100%);
  background-color: var(--bg-surface);
  border: 1px solid var(--border-light);
  border-radius: 18px;
  padding: 30px;
  box-shadow: 0 30px 70px -15px rgba(15, 23, 42, 0.3), 0 0 0 1px rgba(15, 23, 42, 0.02);
}
.icon-warning {
  position: relative;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background-color: var(--detail-red-bg);
  border: 2.5px solid var(--danger);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 18px;
  color: var(--danger);
  font-size: 23px;
}
.icon-ring {
  position: absolute;
  inset: -6px;
  border-radius: 50%;
  border: 1.5px solid var(--detail-red-border);
  opacity: 0.7;
}
h3 {
  font-size: 19px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 8px;
  letter-spacing: -0.02em;
  line-height: 1.3;
}
p {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 24px;
}
.actions {
  display: flex;
  gap: 12px;
}
.actions button {
  flex: 1;
  padding: 11px;
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s;
}
.btn-flat {
  background-color: var(--bg-surface);
  color: var(--text-primary);
  border: 1px solid var(--border-light);
  box-shadow: var(--shadow-sm);
}
.btn-flat:hover {
  border-color: var(--neo-border);
}
.btn-danger-neo {
  background-color: var(--danger);
  color: white;
  border: 2px solid var(--neo-border);
  box-shadow: 3px 3px 0px var(--neo-border);
}
.btn-danger-neo:hover {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0px var(--neo-border);
}
.btn-danger-neo:active {
  transform: translate(2px, 2px);
  box-shadow: 1px 1px 0px var(--neo-border);
}
</style>
