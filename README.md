# Audit CV

Analizador de CVs con IA — sube una descripción de puesto y un PDF, y recibe una puntuación, un porcentaje de cobertura de requisitos, y un desglose de habilidades cumplidas y faltantes. Bilingüe (ES/EN), persistente, y pensado como una herramienta real de screening para reclutadores.

![Vista de cuadrícula](./screenshots/vista-grid.png)
![Vista de lista](./screenshots/vista-lista.png)


## Contenido

- [Funcionalidades](#funcionalidades)
- [Stack técnico](#stack-técnico)
- [Vistazo rápido](#vistazo-rápido)
- [Arquitectura](#arquitectura)
- [Cómo correrlo](#cómo-correrlo)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Variables de entorno](#variables-de-entorno)

## Funcionalidades

- **Análisis con IA** — DeepSeek evalúa un CV contra una descripción de puesto: puntuación 1-10, % de cobertura de requisitos, habilidades detectadas y faltantes (con brecha de tiempo cuando aplica, ej. `FastAPI (-2 años)`), y una justificación. La puntuación y la cobertura están garantizadas por prompt para ser coherentes entre sí y con la lista de faltantes — nunca hay un motivo de penalización que no aparezca explícito en pantalla.
- **Datos de contacto extraídos automáticamente** — correo, teléfono, y enlace principal (GitHub/LinkedIn/portafolio) se extraen del texto del CV por expresión regular, sin depender de la IA. Se muestran como enlaces clicables (`mailto:`, `tel:`, apertura en pestaña nueva) en el detalle de cada candidato.
- **Bilingüe de punta a punta** — la interfaz y el contenido generado por la IA se guardan en español e inglés a la vez; cambiar de idioma es instantáneo, sin volver a llamar al modelo.
- **Persistencia real** — PostgreSQL guarda puestos y candidatos; nada se pierde al refrescar la página.
- **Organización de candidatos** — vista de cuadrícula o de lista, filtros por puntuación, marcar como "prometedor" (visible entre puestos distintos), búsqueda global con atajo `Ctrl+K` / `Cmd+K`.
- **Acciones en lote** — selección múltiple para marcar prometedores o eliminar varios candidatos a la vez.
- **Exportar a CSV** — de la vista filtrada, de una selección, o de todos los favoritos (desde la barra lateral). Incluye nombre, correo, teléfono, enlace, puntuación, cobertura, y habilidades detectadas/faltantes.
- **Responsive** — sidebar tipo drawer en pantallas móviles.
- **Contenerizado** — todo el stack (base de datos, backend, frontend) corre en Podman con un solo comando.

## Stack técnico

**Backend**
- FastAPI (Python) + SQLAlchemy + PostgreSQL 16
- LangChain + DeepSeek para el análisis y la traducción
- PyMuPDF para extracción de texto de PDFs

**Frontend**
- Vue 3 (Composition API) + Pinia + Vue Router + vue-i18n
- Axios para las llamadas a la API

**Infraestructura**
- Podman + podman-compose
- Nginx como servidor estático y proxy inverso hacia el backend
- Build multi-stage para la imagen del frontend

## Vistazo rápido

| Vista móvil | Modal de edición | Confirmación de borrado |
|---|---|---|
| ![Mobile](./screenshots/vista-mobile.png) | ![Editar](./screenshots/modal-editar.png) | ![Eliminar](./screenshots/modal-eliminar.png) |

## Arquitectura

```
┌─────────────┐      /api/*       ┌─────────────┐      SQL      ┌─────────────┐
│   Frontend  │ ────────────────► │   Backend   │ ─────────────► │  PostgreSQL │
│ Vue + Nginx │ ◄──────────────── │   FastAPI   │ ◄───────────── │             │
└─────────────┘     JSON          └──────┬──────┘                └─────────────┘
   :5173 → :80                           │
                                          │ HTTPS
                                          ▼
                                  ┌───────────────┐
                                  │  DeepSeek API │
                                  │  (LangChain)  │
                                  └───────────────┘
```

En producción, Nginx sirve los archivos estáticos del build de Vue y reenvía cualquier ruta `/api/*` al contenedor del backend (`http://backend:8000`) por nombre de servicio dentro de la red interna de Podman.

## Cómo correrlo

### Opción A — Stack completo en Podman (recomendado)

Requiere Podman y `podman-compose` instalados.

```bash
# 1. Configura tu API key de DeepSeek
cp backend/.env.example backend/.env
# edita backend/.env y agrega tu DEEPSEEK_API_KEY

# 2. Construye las imágenes
make build

# 3. Levanta todo (Postgres + backend + frontend)
make up
```

Abre **http://localhost:5173**.

Comandos útiles:

```bash
make status   # confirma que los 3 contenedores estén corriendo
make logs     # logs en vivo de todos los servicios
make down     # detiene y elimina los contenedores (los datos persisten)
```

> **Nota:** si modificas código después de `make up`, los cambios no se reflejan solos — reconstruye el servicio afectado con `podman-compose build backend` o `podman-compose build frontend`, luego `make up` de nuevo.

### Opción B — Desarrollo local (con hot-reload)

Para iterar rápido en código, sin reconstruir imágenes cada vez:

```bash
# Terminal 1 — solo la base de datos en Podman
make postgres

# Terminal 2 — backend con recarga automática
make backend

# Terminal 3 — frontend con recarga automática
make frontend
```

## Estructura del proyecto

```
CV_ANALYTICS/
├── backend/
│   ├── api/routes.py         Endpoints REST
│   ├── core/                 Lógica de análisis, prompts, lectura de PDF, extracción de contacto (regex)
│   ├── models/                Schemas de Pydantic
│   ├── db_models.py            Modelos de SQLAlchemy
│   ├── database.py              Conexión a PostgreSQL
│   ├── Dockerfile
│   └── entrypoint.sh
├── frontend/
│   ├── src/
│   │   ├── components/        Componentes Vue
│   │   ├── stores/              Pinia (estado global)
│   │   ├── views/                 Vistas de la app
│   │   ├── locales/                Diccionarios ES/EN
│   │   └── utils/                   Formato y exportación CSV
│   ├── Dockerfile
│   └── nginx.conf
├── podman-compose.yml
└── Makefile
```

## Variables de entorno

`backend/.env`:

```
DEEPSEEK_API_KEY=tu_clave_aqui
```

En modo contenerizado, `DATABASE_URL` se inyecta automáticamente vía `podman-compose.yml` — no hace falta configurarla a mano.

---

Proyecto de portafolio construido como ejercicio de desarrollo full-stack con IA integrada.