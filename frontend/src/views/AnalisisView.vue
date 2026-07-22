<script setup>
import { onMounted } from 'vue'
import { usePuestosStore } from '../stores/puestos'
import AppTopbar from '../components/AppTopbar.vue'
import AppSidebar from '../components/AppSidebar.vue'
import CandidatePanel from '../components/CandidatePanel.vue'

const store = usePuestosStore()

onMounted(() => {
  store.cargarPuestos()
})
</script>

<template>
  <div class="pagina">
    <AppSidebar />
    <div class="main-wrapper">
      <AppTopbar />
      <CandidatePanel />
    </div>
  </div>
</template>

<style scoped>
.pagina {
  display: flex;
  height: 100vh;
  overflow: hidden;
}
.main-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

@media (max-width: 768px) {
  .pagina {
    height: auto;
    min-height: 100vh;
  }
}
</style>