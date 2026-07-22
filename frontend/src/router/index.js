import { createRouter, createWebHistory } from 'vue-router'
import AnalisisView from '../views/AnalisisView.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            name: 'analisis',
            component: AnalisisView,
        },
    ],
})

export default router