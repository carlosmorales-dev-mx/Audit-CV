import axios from 'axios'

const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
})

export async function listarPuestos() {
    const { data } = await api.get('/puestos')
    return data
}

export async function crearPuesto(titulo, descripcion) {
    const { data } = await api.post('/puestos', { titulo, descripcion })
    return data
}

export async function actualizarPuestoApi(puestoId, titulo, descripcion) {
    const { data } = await api.put(`/puestos/${puestoId}`, { titulo, descripcion })
    return data
}

export async function eliminarPuestoApi(puestoId) {
    await api.delete(`/puestos/${puestoId}`)
}

export async function analizarCv(puestoId, archivo) {
    const formData = new FormData()
    formData.append('cv', archivo)

    const { data } = await api.post(`/puestos/${puestoId}/analizar-cv`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
}

export async function eliminarCandidatoApi(candidatoId) {
    await api.delete(`/candidatos/${candidatoId}`)
}

export async function alternarPrometedorApi(candidatoId) {
    const { data } = await api.patch(`/candidatos/${candidatoId}/prometedor`)
    return data
}