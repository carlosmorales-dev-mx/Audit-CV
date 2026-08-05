# Audit CV

[Español](./README.md) | **[English](./README.en.md)**

AI-powered CV analyzer for recruiters: upload a job description and a candidate's PDF resume, and get a match score, a requirements coverage percentage, and a clear breakdown of which skills the candidate meets and which are missing.

![Grid view](./screenshots/vista-grid.png)
![List view](./screenshots/vista-lista.png)

## Contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Quick look](#quick-look)
- [Architecture](#architecture)
- [Running it](#running-it)
- [Project structure](#project-structure)
- [Environment variables](#environment-variables)

## Features

- **AI-powered analysis** — DeepSeek evaluates a resume against a job description and returns a match score (1-10), a % requirements coverage, detected and missing skills (with experience gaps where relevant, e.g. `FastAPI (-2 years)`), and a justification. Score and coverage are prompt-guaranteed to stay consistent with each other: there's never a penalty reason that isn't explicitly shown on screen.
- **Automatic contact extraction** — email, phone, and primary link (GitHub/LinkedIn/portfolio) are extracted from the resume text via regex, without relying on the model. They're shown as clickable links (`mailto:`, `tel:`, opens in a new tab) in each candidate's detail view.
- **Fully bilingual** — both the UI and the AI-generated content are stored in Spanish and English simultaneously; switching languages is instant and never re-calls the model.
- **Real persistence** — PostgreSQL stores jobs and candidates; nothing is lost on page refresh.
- **Candidate organization** — grid or list view, score filters, "promising" flag (visible across different job postings), global search with `Ctrl+K` / `Cmd+K`.
- **Bulk actions** — multi-select to flag as promising or delete several candidates at once.
- **CSV export** — from the filtered view, a selection, or all favorites (from the sidebar). Includes name, email, phone, link, score, coverage, and detected/missing skills.
- **Responsive** — drawer-style sidebar on mobile screens.
- **Containerized** — the whole stack (database, backend, frontend) runs with a single Podman command.

## Tech stack

**Backend**
- FastAPI (Python) + SQLAlchemy + PostgreSQL 16
- LangChain + DeepSeek for analysis and translation
- PyMuPDF for PDF text extraction

**Frontend**
- Vue 3 (Composition API) + Pinia + Vue Router + vue-i18n
- Axios for API calls

**Infrastructure**
- Podman + podman-compose
- Nginx as static file server and reverse proxy to the backend
- Multi-stage build for the frontend image

## Quick look

| Mobile view | Edit modal | Delete confirmation |
|---|---|---|
| ![Mobile](./screenshots/vista-mobile.png) | ![Edit](./screenshots/modal-editar.png) | ![Delete](./screenshots/modal-eliminar.png) |

## Architecture

```
┌─────────────┐     /api/*      ┌─────────────┐      SQL      ┌─────────────┐
│   Frontend  │ ───────────────►│   Backend   │───────────────►│  PostgreSQL │
│ Vue + Nginx │◄────────────────│   FastAPI   │◄────────────────│             │
└─────────────┘       JSON      └──────┬──────┘                └─────────────┘
   :5173 → :80                         │
                                        │ HTTPS
                                        ▼
                                ┌───────────────┐
                                │  DeepSeek API │
                                │  (LangChain)  │
                                └───────────────┘
```

In production, Nginx serves the static Vue build and forwards any `/api/*` route to the backend container (`http://backend:8000`) by service name within Podman's internal network.

## Running it

### Option A — Full stack in Podman (recommended)

Requires Podman and `podman-compose` installed.

```bash
# 1. Set your DeepSeek API key
cp backend/.env.example backend/.env
# edit backend/.env and add your DEEPSEEK_API_KEY

# 2. Build the images
make build

# 3. Bring up everything (Postgres + backend + frontend)
make up
```

Open **http://localhost:5173**.

Useful commands:

```bash
make status   # confirm all 3 containers are running
make logs     # live logs for all services
make down     # stop and remove containers (data persists)
```

> **Note:** if you change code after `make up`, changes don't apply automatically — rebuild the affected service with `podman-compose build backend` or `podman-compose build frontend`, then run `make up` again.

### Option B — Local development (with hot-reload)

To iterate quickly on code without rebuilding images every time:

```bash
# Terminal 1 — database only, in Podman
make postgres

# Terminal 2 — backend with auto-reload
make backend

# Terminal 3 — frontend with auto-reload
make frontend
```

## Project structure

```
CV_ANALYTICS/
├── backend/
│   ├── api/
│   │   └── routes.py       # REST endpoints
│   ├── core/                # Analysis logic, prompts, PDF parsing, contact extraction (regex)
│   ├── models/               # Pydantic schemas
│   ├── db_models.py         # SQLAlchemy models
│   ├── database.py          # PostgreSQL connection
│   ├── Dockerfile
│   └── entrypoint.sh
├── frontend/
│   ├── src/
│   │   ├── components/      # Vue components
│   │   ├── stores/          # Pinia (global state)
│   │   ├── views/           # App views
│   │   ├── locales/         # ES/EN dictionaries
│   │   └── utils/           # Formatting and CSV export
│   ├── Dockerfile
│   └── nginx.conf
├── podman-compose.yml
└── Makefile
```

## Environment variables

`backend/.env`:

```
DEEPSEEK_API_KEY=your_key_here
```

In containerized mode, `DATABASE_URL` is injected automatically via `podman-compose.yml` — no manual setup needed.

---

Portfolio project built as a full-stack development exercise with integrated AI.