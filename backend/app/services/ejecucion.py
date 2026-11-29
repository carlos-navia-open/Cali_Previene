"""Servicio de ejecución: registrar la ejecución de un caso con evidencia y
consultar el seguimiento (D-01..D-05, D-09, D-11; EXEC-01/02/03).

- C-3: todo el ciclo leer-validar-escribir-confirmar ocurre bajo la MISMA
  cerradura de proceso que la ingesta y las decisiones (`cerradura_ingesta`) —
  un upload no confirma entre la guardia y el borrado de una purga.
- D-05/Pitfall 2: la transición de estado actualiza `Decision.estado` IN-PLACE
  en la fila vigente — el historial append-only protege el CONTENIDO y NUNCA
  se crean versiones fantasma de solo-estado.
- T-04-01/T-04-02/T-04-03: los binarios se validan por magic bytes + límites
  y se guardan con nombre generado server-side (uuid4) — el nombre del cliente
  JAMÁS participa en rutas de disco.
"""
from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import BACKEND_ROOT, get_settings
from app.models import Decision, Ejecucion, Evidencia, Persona
from app.schemas.ejecucion import CierreDTO, EjecucionNuevaDTO
from app.services.cerradura import cerradura_ingesta
from app.services.decisiones import PersonaNoEncontrada, ServicioDecisiones

# T-04-03 (Pitfall 4): límites de upload — 10 MB por archivo, máximo 10
# archivos por ejecución, lectura acotada (TAMANO_MAXIMO + 1) y rechazo 422.
TAMANO_MAXIMO = 10 * 1024 * 1024
MAXIMO_ARCHIVOS = 10

# T-04-02: prefijos magic bytes con su extensión whitelist derivada — la
# extensión del archivo se DEDUCE del prefijo reconocido, nunca del nombre
# del cliente (JPEG→.jpg, PNG→.png, PDF→.pdf).
# WR-02: WebP NO va aquí — TODO contenedor RIFF (WAV, AVI, otro) abre con
# b"RIFF"; la firma real b"WEBP" vive en el índice 8–12 del header y se
# verifica aparte en _extension_por_magic.
MAGIC_BYTES = (
    (b"\xff\xd8\xff", ".jpg"),
    (b"\x89PNG\r\n\x1a\n", ".png"),
    (b"%PDF", ".pdf"),
)

# Complemento de la triple validación (magic bytes + extensión derivada +
# content-type declarado): si el cliente declara un content-type, debe ser de
# la whitelist — un binario mentiroso ya queda atrapado por los magic bytes.
CONTENT_TYPES_VALIDOS = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "application/pdf",
}

# D-11: sugerencia de próxima revisión a +28 días de la fecha real
# ("+4 semanas" del EXEC-03).
DIAS_PROXIMA_REVISION = 28


def _extension_por_magic(contenido: bytes) -> str | None:
    """Deduce la extensión whitelist de los magic bytes (T-04-02).

    WR-02: WebP se verifica por su firma REAL — aceptar cualquier archivo
    que abra con b"RIFF" guardaría un WAV/AVI como {uuid}.webp; la firma
    b"WEBP" solo existe en el índice 8–12 del header.
    """
    for prefijo, ext in MAGIC_BYTES:
        if contenido.startswith(prefijo):
            return ext
    if len(contenido) >= 12 and contenido[8:12] == b"WEBP":
        return ".webp"
    return None


class DecisionNoEncontrado(LookupError):
    """La decisión no existe (→ 404)."""


class EvidenciaInvalida(ValueError):
    """La evidencia (archivos, nota o fechas) no cumple la validación (→ 422)."""


class EstadoInvalido(ValueError):
    """La transición de estado pedida no es válida (→ 409)."""


class CasoNoPropio(LookupError):
    """El rol operación intenta ejecutar un caso ajeno (→ 403, T-5-05).

    Guard de propiedad (D-01, ROLE-02): Decision.responsable_id debe ser la
    Persona del usuario autenticado; administración ejecuta en cualquier caso.
    """


def _directorio_evidencias() -> Path:
    """Carpeta de evidencias resuelta contra BACKEND_ROOT (patrón clips_dir).

    Lee get_settings() en CADA llamada: las pruebas redirigen la carpeta con
    la variable EVIDENCIAS_DIR + get_settings.cache_clear() (la configuración
    está cacheada con @lru_cache — hallazgo de revisión de 04-01).
    """
    ruta = Path(get_settings().evidencias_dir)
    return ruta if ruta.is_absolute() else BACKEND_ROOT / ruta


class ServicioEjecucion:
    """Máquina de estados del caso bajo la cerradura compartida con la ingesta."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _validar_propiedad(self, decision: Decision, usuario: object) -> None:
        """Guard de propiedad (ROLE-02, T-5-05): el rol operación SOLO ejecuta
        casos propios (Decision.responsable_id == usuario.persona_id).
        Administración ejecuta en cualquier caso (matriz D-01). Otros roles no
        llegan aquí (require_rol del router los rechaza con 403)."""
        if usuario is None or getattr(usuario, "rol", None) != "operacion":
            return
        if decision.responsable_id != getattr(usuario, "persona_id", None):
            raise CasoNoPropio(
                "Solo puede registrar ejecución en los casos que tiene asignados."
            )

    # ------------------------------------------------------------- registro
    def registrar_ejecucion(
        self,
        decision_id: int,
        datos: EjecucionNuevaDTO,
        fotos: list[UploadFile],
        documento: UploadFile | None = None,
        usuario: object | None = None,
    ) -> Ejecucion:
        """Registra la ejecución de la decisión VIGENTE y pasa el caso a
        seguimiento (D-01..D-05, D-11; EXEC-01/EXEC-02).

        Validaciones operables: decisión existente (404), decisión VIGENTE del
        evento (409 si llega una versión histórica), estado origen
        decidida/en_curso (409), nota + fecha real + ≥1 foto (422 con los
        copies del UI-SPEC), límites de archivos (422), responsable existente
        (422 — D-04) y caso PROPIO para el rol operación (403 — ROLE-02).
        """
        with cerradura_ingesta:  # C-3: misma cerradura que ingesta y decisiones
            decision = self.session.get(Decision, decision_id)
            if decision is None:
                raise DecisionNoEncontrado("Decisión no encontrada.")

            # Guard de propiedad ANTES de cualquier validación de contenido
            # (T-5-05): operación solo en casos propios — 403 CasoNoPropio.
            self._validar_propiedad(decision, usuario)

            # Solo la fila VIGENTE del evento acepta ejecución (hallazgo de
            # revisión: un decision_id de versión histórica es 409 operable).
            vigente = ServicioDecisiones(self.session).decision_vigente(decision.evento_id)
            if vigente is None or vigente.id != decision.id:
                raise EstadoInvalido("Solo la decisión vigente acepta ejecución.")

            # D-05: la ejecución parte de un caso decidido o en curso; los
            # demás estados (seguimiento/cerrada/anulada) son 409 operable.
            if decision.estado not in ("decidida", "en_curso"):
                raise EstadoInvalido(
                    "Solo un caso decidido o en curso acepta ejecución."
                )

            # D-01/D-02: nota, fecha real y ≥1 foto obligatorias — 422 con los
            # copies bloqueados del UI-SPEC.
            if datos.nota is None or not datos.nota.strip():
                raise EvidenciaInvalida(
                    "Escriba la nota de ejecución: explique qué se hizo."
                )
            if datos.fecha_real is None:
                raise EvidenciaInvalida("Indique la fecha real de ejecución.")
            if not fotos:
                raise EvidenciaInvalida(
                    "Adjunte al menos una fotografía de la intervención."
                )

            archivos = list(fotos) + ([documento] if documento is not None else [])
            if len(archivos) > MAXIMO_ARCHIVOS:
                raise EvidenciaInvalida(
                    f"Máximo {MAXIMO_ARCHIVOS} archivos por ejecución."
                )

            # D-04: responsable sugerido de la decisión, editable; si llega,
            # debe existir en el catálogo de personas (422 operable).
            if datos.responsable_id is not None:
                if self.session.get(Persona, datos.responsable_id) is None:
                    raise PersonaNoEncontrada(
                        "Quien ejecutó no existe en el catálogo de personas."
                    )
            responsable_id = (
                datos.responsable_id
                if datos.responsable_id is not None
                else decision.responsable_id
            )

            # D-11: próxima revisión sugerida a +28 días de la fecha real
            # cuando el cliente no la envía (editable).
            proxima = datos.proxima_revision or (
                datos.fecha_real + timedelta(days=DIAS_PROXIMA_REVISION)
            )

            # WR-01: validar TODO el lote en memoria (leer + tamaño +
            # content-type + magic bytes) ANTES de tocar el disco — si la
            # foto 3 de 5 falla, las 1–2 no quedan huérfanas en estáticos
            # sin fila en `evidencia`.
            fotos_validadas = [
                (foto, *self._validar_evidencia(foto)) for foto in fotos
            ]
            documento_validado = (
                (documento, *self._validar_evidencia(documento))
                if documento is not None
                else None
            )

            ejecucion = Ejecucion(
                decision_id=decision.id,
                responsable_id=responsable_id,
                nota=datos.nota.strip(),
                fecha_real=datos.fecha_real,
                proxima_revision=proxima,
            )
            self.session.add(ejecucion)
            self.session.flush()  # asigna ejecucion.id para las evidencias

            # WR-01: la escritura a disco ocurre SOLO cuando todo el lote
            # quedó validado, inmediatamente antes del commit.
            for archivo, contenido, extension in fotos_validadas:
                ruta = self._escribir_evidencia(contenido, extension)
                self.session.add(
                    Evidencia(
                        ejecucion_id=ejecucion.id,
                        ruta=ruta,
                        tipo="foto",
                        # Trazabilidad únicamente: JAMÁS se usa para rutas.
                        nombre_original=(archivo.filename or None)[:255]
                        if archivo.filename
                        else None,
                    )
                )
            if documento_validado is not None:
                archivo, contenido, extension = documento_validado
                ruta = self._escribir_evidencia(contenido, extension)
                self.session.add(
                    Evidencia(
                        ejecucion_id=ejecucion.id,
                        ruta=ruta,
                        tipo="documento",
                        nombre_original=(archivo.filename or None)[:255]
                        if archivo.filename
                        else None,
                    )
                )

            # D-05/Pitfall 2: estado IN-PLACE en la fila vigente — sin versión
            # nueva; la auditoría de la transición vive en `ejecucion`.
            decision.estado = "seguimiento"
            self.session.commit()
            return ejecucion

    # ------------------------------------------------------------- cierre
    def cerrar_caso(self, decision_id: int, datos: "CierreDTO") -> Decision:
        """Cierra el caso con auditoría (D-05/D-06/D-08; EXEC-02).

        Solo un caso en SEGUIMIENTO se cierra (tiene ejecución registrada que
        validar); quien cierra es una identidad del catálogo DISTINTA del
        ejecutor de la última ejecución (D-06 — guard server-side "no juez y
        parte"). Actualiza la fila vigente IN-PLACE (Pitfall 2) con las
        columnas de auditoría: cerrada_por_id + fecha_cierre + observaciones
        opcionales (D-08).

        "Requiere nueva intervención" (D-07) NO es un endpoint de este
        servicio: el decisor registra una decisión v{n+1} por el POST de
        Fase 3 sobre el mismo evento — esa versión nueva nace "en_curso"
        (enmienda D-05) y el caso vuelve a estar encargado con nuevo
        responsable y fecha objetivo.
        """
        with cerradura_ingesta:  # C-3: misma cerradura que ingesta y decisiones
            decision = self.session.get(Decision, decision_id)
            if decision is None:
                raise DecisionNoEncontrado("Decisión no encontrada.")

            # Solo la fila VIGENTE del evento acepta ejecución/cierre.
            vigente = ServicioDecisiones(self.session).decision_vigente(decision.evento_id)
            if vigente is None or vigente.id != decision.id:
                raise EstadoInvalido(
                    "Solo la decisión vigente acepta ejecución/cierre."
                )

            # D-05/D-06: solo un caso con ejecución registrada se cierra.
            if decision.estado != "seguimiento":
                raise EstadoInvalido("Solo un caso en seguimiento puede cerrarse.")

            # La identidad de quien valida es OBLIGATORIA y existe (D-06).
            if self.session.get(Persona, datos.cerrada_por_id) is None:
                raise PersonaNoEncontrada(
                    "Quien cierra no existe en el catálogo de personas."
                )

            # Guard server-side D-06 (hallazgo de revisión): la UI pide una
            # identidad distinta del ejecutor y el backend lo FUERZA — no
            # juez y parte.
            ultima = self.ultima_ejecucion(decision.id)
            if ultima is not None and ultima.responsable_id == datos.cerrada_por_id:
                raise EstadoInvalido(
                    "Quien cierra debe ser distinto de quien ejecutó (no juez y parte)."
                )

            decision.estado = "cerrada"
            decision.cerrada_por_id = datos.cerrada_por_id
            decision.fecha_cierre = datetime.now()
            # D-08: la nota al cerrar es OPCIONAL.
            decision.observaciones_cierre = datos.observaciones
            self.session.commit()
            return decision

    # ------------------------------------------------------------- consultas
    def ultima_ejecucion(self, decision_id: int) -> Ejecucion | None:
        """Última ejecución registrada de un caso (para el detalle y el cierre)."""
        return self.session.scalar(
            select(Ejecucion)
            .where(Ejecucion.decision_id == decision_id)
            .order_by(Ejecucion.id.desc())
            .limit(1)
        )

    # ------------------------------------------------------------- evidencia
    def _validar_evidencia(self, archivo: UploadFile) -> tuple[bytes, str]:
        """Lee y valida UN archivo de evidencia SIN escribir a disco (WR-01);
        devuelve (contenido, extensión deducida del magic).

        Triple validación server-side (T-04-02/T-04-03): tamaño acotado con
        lectura de TAMANO_MAXIMO + 1 bytes, magic bytes con whitelist
        (JPEG/PNG/WebP/PDF) y content-type declarado de la whitelist. La
        extensión se DEDUCE del magic reconocido (_extension_por_magic) —
        nunca del nombre del cliente.
        """
        contenido = archivo.file.read(TAMANO_MAXIMO + 1)
        if len(contenido) > TAMANO_MAXIMO:
            raise EvidenciaInvalida(
                "El archivo supera el tamaño máximo permitido (10 MB)."
            )
        declarado = (archivo.content_type or "").split(";")[0].strip().lower()
        if declarado and declarado not in CONTENT_TYPES_VALIDOS:
            raise EvidenciaInvalida(
                "Ese archivo no es una foto válida (JPG, PNG o WebP) o supera "
                "el tamaño máximo."
            )
        extension = _extension_por_magic(contenido)  # validación por magic
        if extension is None:
            raise EvidenciaInvalida(
                "Ese archivo no es una foto válida (JPG, PNG o WebP) o supera "
                "el tamaño máximo."
            )
        return contenido, extension

    def _escribir_evidencia(self, contenido: bytes, extension: str) -> str:
        """Escribe UN archivo YA VALIDADO a estáticos y devuelve la ruta
        relativa bajo estáticos (patrón D-23: la BD guarda
        "evidencias/{archivo}"). WR-01: solo se llama después de validar TODO
        el lote, inmediatamente antes del commit.

        T-04-01: nombre generado server-side — uuid4().hex + extensión
        whitelist derivada de los magic bytes; el nombre del cliente jamás
        toca el sistema de archivos (path traversal).
        """
        nombre = f"{uuid.uuid4().hex}{extension}"
        destino = _directorio_evidencias()
        destino.mkdir(parents=True, exist_ok=True)
        (destino / nombre).write_bytes(contenido)
        return f"evidencias/{nombre}"
