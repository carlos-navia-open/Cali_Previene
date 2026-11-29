"""Configuración central del backend (D-12: el conmutador de fuente vive aquí).

La configuración se lee de variables de entorno / archivo `.env` vía
pydantic-settings. Cambiar de fuente de eventos es UN solo punto de
configuración: `FUENTE_EVENTOS` (DATA-03, D-12) — la interfaz y la API
no cambian.
"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Raíz de `backend/` — independiente del directorio de trabajo desde el que
# se invoque uv o pytest (misma lección que la ruta del JSON: nunca confiar en el CWD).
BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # IN-02: el `.env` se resuelve contra BACKEND_ROOT, no contra el CWD —
    # misma lección que el resto del módulo (los comandos documentados usan
    # `uv run --directory backend`, pero nada debe depender del directorio
    # de trabajo).
    model_config = SettingsConfigDict(env_file=BACKEND_ROOT / ".env", env_file_encoding="utf-8")

    # D-12: conmutador de fuente. Hoy solo existe "simulado"; la futura API CGM
    # se agrega en la factory sin tocar interfaz (DATA-03).
    fuente_eventos: str = "simulado"

    # D-03: SQLite de archivo local para el piloto. La ruta relativa se resuelve
    # contra BACKEND_ROOT (ver app/db.py), no contra el CWD.
    database_url: str = "sqlite:///./data/cali_previene.db"

    # D-23: carpeta estática donde viven los clips de demostración.
    clips_dir: str = "static/clips"

    # D-03 (Fase 4): carpeta estática de las evidencias de ejecución — mismo
    # patrón que clips_dir: ruta relativa resuelta contra BACKEND_ROOT (ver
    # services/ejecucion.py). Las pruebas la redirigen a tmp_path con la
    # variable de entorno EVIDENCIAS_DIR (pydantic-settings la lee por nombre
    # de campo) + get_settings.cache_clear() — get_settings está cacheada con
    # @lru_cache, así que el env var solo aplica tras limpiar la caché.
    evidencias_dir: str = "static/evidencias"

    # D-09 (Fase 5): contraseña inicial del usuario "admin" sembrado en el
    # arranque (services/seed_usuarios.py) — SOLO se guarda como hash argon2id.
    # El manual de administración exige cambiarla en el primer ingreso; en
    # despliegue se fija con la variable ADMIN_CONTRASENA_INICIAL.
    admin_contrasena_inicial: str = "CaliPreviene2026"

    # D-09 / hallazgo IN-1 de 05-REVIEW: la cookie de sesión lleva
    # secure=True solo cuando la app sirve por HTTPS (activar con
    # COOKIES_SEGURAS=true en despliegue). En desarrollo local (http) debe
    # quedar en false: el navegador descartaría la cookie.
    cookies_seguras: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
