.PHONY: postgres backend frontend down status help up build logs stop

help:
	@echo "── Desarrollo local ──"
	@echo "  make postgres  - levanta solo PostgreSQL (Podman)"
	@echo "  make backend   - arranca el backend local (FastAPI + venv)"
	@echo "  make frontend  - arranca el frontend local (Vite)"
	@echo ""
	@echo "── Stack completo en Podman ──"
	@echo "  make build     - construye las imágenes de backend y frontend"
	@echo "  make up        - levanta TODO el stack (db + backend + frontend)"
	@echo "  make down      - detiene y elimina los contenedores"
	@echo "  make stop      - detiene sin eliminar (conserva datos)"
	@echo "  make logs      - muestra logs en vivo de todos los servicios"
	@echo "  make status    - muestra el estado de los contenedores"

postgres:
	podman-compose up -d db
	@echo "✓ PostgreSQL corriendo en localhost:5432"

backend:
	cd backend && source venv/bin/activate && fastapi dev main.py

frontend:
	cd frontend && pnpm dev

build:
	podman-compose build

up:
	podman-compose up -d
	@echo "✓ Stack completo corriendo:"
	@echo "  Frontend:  http://localhost:5173"
	@echo "  Backend:   http://localhost:8000/docs"
	@echo "  Postgres:  localhost:5432"

down:
	podman-compose down

stop:
	podman-compose stop

logs:
	podman-compose logs -f

status:
	podman ps
