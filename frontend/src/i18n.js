import { createI18n } from 'vue-i18n'
import es from './locales/es.json'
import en from './locales/en.json'

const idiomaGuardado = localStorage.getItem('audit-cv-idioma') || 'es'

export default createI18n({
    legacy: false,
    locale: idiomaGuardado,
    fallbackLocale: 'en',
    messages: { es, en },
})