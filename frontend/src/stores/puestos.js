import { defineStore } from 'pinia'
import * as api from '../services/api'

export const usePuestosStore = defineStore('puestos', {
    state: () => ({
        puestos: [],
        puestoActivoId: null,
        cargando: false,
    }),

    getters: {
        puestoActivo(state) {
            return state.puestos.find((p) => p.id === state.puestoActivoId) || null
        },

        candidatosDelPuestoActivo(state) {
            const puesto = state.puestos.find((p) => p.id === state.puestoActivoId)
            return puesto ? puesto.candidatos : []
        },

        prometedores(state) {
            const resultado = []
            for (const puesto of state.puestos) {
                for (const candidato of puesto.candidatos) {
                    if (candidato.prometedor) {
                        resultado.push({ ...candidato, puestoTitulo: puesto.titulo })
                    }
                }
            }
            return resultado
        },
    },

    actions: {
        async cargarPuestos() {
            this.cargando = true
            try {
                this.puestos = await api.listarPuestos()
                if (!this.puestoActivoId && this.puestos.length) {
                    this.puestoActivoId = this.puestos[0].id
                }
            } finally {
                this.cargando = false
            }
        },

        async agregarPuesto(titulo, descripcion) {
            const nuevoPuesto = await api.crearPuesto(titulo, descripcion)
            this.puestos.push(nuevoPuesto)
            this.puestoActivoId = nuevoPuesto.id
        },

        async actualizarPuesto(puestoId, titulo, descripcion) {
            const actualizado = await api.actualizarPuestoApi(puestoId, titulo, descripcion)
            const index = this.puestos.findIndex((p) => p.id === puestoId)
            if (index !== -1) this.puestos[index] = actualizado
        },

        async eliminarPuesto(puestoId) {
            await api.eliminarPuestoApi(puestoId)
            this.puestos = this.puestos.filter((p) => p.id !== puestoId)
            if (this.puestoActivoId === puestoId) {
                this.puestoActivoId = this.puestos.length ? this.puestos[0].id : null
            }
        },

        seleccionarPuesto(puestoId) {
            this.puestoActivoId = puestoId
        },

        async agregarCandidato(puestoId, archivo) {
            const nuevoCandidato = await api.analizarCv(puestoId, archivo)
            const puesto = this.puestos.find((p) => p.id === puestoId)
            if (puesto) puesto.candidatos.push(nuevoCandidato)
        },

        async eliminarCandidato(puestoId, candidatoId) {
            await api.eliminarCandidatoApi(candidatoId)
            const puesto = this.puestos.find((p) => p.id === puestoId)
            if (puesto) puesto.candidatos = puesto.candidatos.filter((c) => c.id !== candidatoId)
        },

        async alternarPrometedor(puestoId, candidatoId) {
            const actualizado = await api.alternarPrometedorApi(candidatoId)
            const puesto = this.puestos.find((p) => p.id === puestoId)
            if (!puesto) return
            const index = puesto.candidatos.findIndex((c) => c.id === candidatoId)
            if (index !== -1) puesto.candidatos[index] = actualizado
        },
    },
})