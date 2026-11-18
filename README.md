# Cali Previene

Aplicación web que convierte los casi-accidentes (*nearness*, medidos con PET —
Post-Encroachment Time) que detecta la **Plataforma central CGM Cali y
analítica de tráfico** en **prioridades explicadas, recomendaciones y
decisiones registradas** para la Secretaría de Movilidad de Santiago de Cali.

> ⚠ **Datos de demostración:** mientras llegue el acceso autorizado a la
> plataforma, la aplicación opera con datos **simulados** marcados
> (`es_simulado = true` en la base de datos y en la API), calibrados con el
> ejemplo agregado de la fuente.

## ¿Qué hace esta aplicación?

1. **Ingesta:** carga los eventos nearness desde la fuente configurada
   (hoy: el proveedor simulado que lee `Idea/Context/Datos/datos-cgm-jun-ago-2026.json`).
2. **Priorización (Fase 2):** ordena los eventos con reglas transparentes —
   actor vulnerable primero (motociclista en el piloto), luego PET ascendente.
3. **Decisión registrada (Fases 3–4):** muestra el video como evidencia,
   sugiere recomendaciones y deja registro de quién decidió y cuándo.

## Prerrequisitos (portables — sin instalaciones de sistema)

| Herramienta | Uso | Verificación |
|---|---|---|
| [uv](https://docs.astral.sh/uv/) | gestor de Python del backend | `uv --version` |
| [npm](https://nodejs.org) (Node 22 LTS) | gestor de paquetes del frontend | `npm --version` |

No se requiere Docker, PostgreSQL ni ninguna otra instalación de sistema.

## Montar el proyecto

```powershell
# 1. Dependencias del backend (crea backend/.venv con uv)
uv sync --directory backend

# 2. Dependencias del frontend
npm --prefix frontend install

# 3. Clips de demostración para el video (descarga única; luego la app es offline)
uv run python scripts/descargar_clips.py
```

## Correr la aplicación en local

Abrir **dos terminales** en la raíz del proyecto:

```powershell
# Terminal 1 — backend FastAPI en http://localhost:8000 (docs API: /docs)
npm run dev:backend

# Terminal 2 — frontend Vite en http://localhost:5173 (proxy /api y /media)
npm run dev:frontend
```

Luego abrir <http://localhost:5173> e ir a **Administración** para cargar los
datos de demostración con un clic.

### Demo de un solo proceso (sin Node)

Si el frontend ya está compilado (`npm --prefix frontend run build`), el
backend sirve el build directamente en <http://localhost:8000> — útil para
mostrar la aplicación sin entorno de desarrollo.

## Correr las pruebas

Un solo comando desde la raíz ejecuta las dos suites (Vitest + pytest):

```powershell
npm run test
```

## Cargar datos por CLI (alternativa a la página /admin)

```powershell
uv run --directory backend python -m app.cli_ingesta cargar
```

## Dónde está la documentación

| Ruta | Contenido |
|---|---|
| `docs/operacion/README.md` | Operación completa: montar, cargar, respaldar, problemas |
| `docs/datos/generador.md` | Cómo funciona y cómo se calibra el simulador |
| `docs/adr/` | Decisiones de arquitectura (ADRs) |
| `docs/manuales/` | Manuales de usuario (esqueleto — Fase 1) |
| `Idea/Context/` | Material fuente: alcance, datos de ejemplo y sketch del PMV |

## Estructura del repositorio

```
backend/    API FastAPI + SQLAlchemy + SQLite (app/, tests/)
frontend/   React + Vite + TypeScript + Bootstrap 5 (src/, tests Vitest)
scripts/    Utilidades (descarga de clips de demostración)
docs/       Documentación de operación, datos, ADRs y manuales
Idea/       Material fuente (no se modifica desde la aplicación)
```
