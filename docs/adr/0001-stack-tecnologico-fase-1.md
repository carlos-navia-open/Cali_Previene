# ADR 0001: Stack tecnológico de la Fase 1

- **Estado:** Aceptada
- **Fecha:** 2026-11-17
- **Decisores:** Melissa (Secretaría) + ENRUTA + agentes de IA
- **Requisitos:** DATA-01, DATA-02, DATA-03

## Contexto

Cali Previene necesita una aplicación web completa (no un HTML estático) que
opere en el equipo de Melissa, donde **no se permite instalar software** (ni
Docker ni PostgreSQL como servicio). El equipo es pequeño (Melissa + apoyo TI
de ENRUTA + agentes de IA) y el sistema debe sobrevivir a cambios de
administración pública.

## Decisión

- **Backend:** Python 3.11+ con **FastAPI** y **SQLAlchemy 2.0** (estilo
  tipado), servido por **uvicorn**.
- **Base de datos:** **SQLite** de archivo local (`backend/data/cali_previene.db`)
  — sin servicio que instalar; la migración futura a PostgreSQL es trivial por
  la capa de datos desacoplada.
- **Frontend:** **React + Vite + TypeScript (strict) + Bootstrap 5** con
  react-router-dom y react-bootstrap.
- **Gestores:** **uv** (backend) y **npm** (frontend) — portables, sin
  instalaciones de sistema.
- **Migraciones:** ninguna en Fase 1 — `Base.metadata.create_all` al arrancar
  (lifespan). La BD es desechable por diseño: purgar/recargar es una función
  del producto (D-11) y un cambio de esquema = borrar el `.db` y recargar.
  **Alembic llega cuando lleguen datos reales.**
- **Sin Docker** en el piloto.

## Consecuencias

- ✅ Un funcionario puede montar el proyecto con `uv sync` + `npm install`.
- ✅ La demo corre en un solo proceso (el backend sirve `frontend/dist`).
- ⚠ SQLite no soporta escritura concurrente intensa — suficiente para el
  piloto (pocos operadores, cargas por lote).
- ⚠ Sin migraciones: cualquier cambio de modelo exige borrar la BD de
  desarrollo y recargar (documentado en `docs/operacion/README.md`).
