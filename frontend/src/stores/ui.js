import { defineStore } from 'pinia'

export const useUiStore = defineStore('ui', {
  state: () => ({
    sidebarAbierto: false,
    busqueda: '',
    vistaLista: false,
    resultadosBusqueda: null, // null = sin búsqueda activa
  }),
  actions: {
    alternarSidebar() {
      this.sidebarAbierto = !this.sidebarAbierto
    },
    cerrarSidebar() {
      this.sidebarAbierto = false
    },
    setResultadosBusqueda(n) {
      this.resultadosBusqueda = n
    },
  },
})
