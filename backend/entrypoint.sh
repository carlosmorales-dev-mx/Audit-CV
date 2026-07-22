#!/bin/sh
set -e

echo "Esperando a PostgreSQL..."
python -c "
import time
import psycopg2
import os

url = os.getenv('DATABASE_URL')
for intento in range(30):
    try:
        psycopg2.connect(url).close()
        print('PostgreSQL listo.')
        break
    except psycopg2.OperationalError:
        print(f'Intento {intento + 1}/30 — Postgres no responde aún, esperando...')
        time.sleep(1)
else:
    raise SystemExit('No se pudo conectar a PostgreSQL tras 30 intentos.')
"

echo "Creando tablas si no existen..."
python init_db.py

echo "Arrancando FastAPI..."
exec fastapi run main.py --host 0.0.0.0 --port 8000
