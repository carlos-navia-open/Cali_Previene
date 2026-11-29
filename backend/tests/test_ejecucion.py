"""Pruebas de ejecución y seguimiento (EXEC-01/02/03; D-01..D-05, D-09, D-11).

Patrón de test_decisiones.py: fixtures `cliente`/`sesion_prueba` de conftest;
eventos, catálogos y decisiones artesanales por sesión — sin dataset del
generador. Los binarios de evidencia son bytes INLINE — NINGÚN binario en el
repo (la carpeta de evidencias se redirige a tmp_path con el fixture
`evidencias_tmp`, que además limpia la caché de get_settings).
"""
from __future__ import annotations

from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import (
    ActorVial,
    CausaProbable,
    Decision,
    Ejecucion,
    Evidencia,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
)
from app.services.priorizacion import banda_de

# ---------------------------------------------------------------- binarios inline
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 256
JPG_BYTES = b"\xff\xd8\xff" + b"1" * 256
PDF_BYTES = b"%PDF-1.4\n" + b"2" * 256
MENTIROSO_BYTES = b"MZ\x00\x00" + b"3" * 256  # cabecera EXE: magic no reconocido


# ---------------------------------------------------------------- fixtures artesanales
@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas (ejecutor, registrador, cerrador)."""
    causa = (
        sesion_prueba.query(CausaProbable).filter(CausaProbable.nombre == "Semáforo").first()
    )
    if causa is None:
        causa = CausaProbable(nombre="Semáforo")
        sesion_prueba.add(causa)
        sesion_prueba.flush()

    rec = RecomendacionCatalogo(
        causa_probable_id=causa.id,
        titulo="Ajustar el temporizador del semáforo",
        tipo_intervencion="Ajuste operativo",
        riesgo_que_ataca="Conflicto por tiempo insuficiente de cruce",
        descripcion="Revisar y ajustar los tiempos del semáforo de la intersección.",
        responsable_tipico="Secretaría de Movilidad",
        plazo_tipico="2 semanas",
        prerrequisitos="Diagnóstico técnico previo",
        requiere_apoyo_externo=False,
    )
    responsable = Persona(nombre="Agente de tránsito Uno", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria de decisión Dos", rol="decision")
    cerrador = Persona(nombre="Coordinadora de cierre Tres", rol="decision")
    sesion_prueba.add_all([rec, responsable, registrador, cerrador])
    sesion_prueba.commit()
    return {
        "causa_id": causa.id,
        "recomendacion_id": rec.id,
        "responsable_id": responsable.id,
        "registrado_por_id": registrador.id,
        "cerrador_id": cerrador.id,
    }


def _crear_evento(sesion: Session, nombre: str, pet: float = 0.8) -> int:
    inter = Interseccion(nombre=nombre)
    actor = sesion.query(ActorVial).filter(ActorVial.nombre == "Motocicleta").first()
    if actor is None:
        actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
        sesion.add(actor)
        sesion.flush()
    # Ajuste 1 (2026-11-26): el detalle del evento resuelve el actor prioritario
    # vigente ("Peatón") contra el catálogo — el catálogo artesanal debe traerlo.
    if sesion.query(ActorVial).filter(ActorVial.nombre == "Peatón").first() is None:
        sesion.add(ActorVial(nombre="Peatón", peso_relativo=0.8))
        sesion.flush()
    sesion.add(inter)
    sesion.flush()  # asigna inter.id ANTES de crear el evento
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 15, 8, 30),
        pet_segundos=pet,
        actor_principal_id=actor.id,
        banda=banda_de(pet),  # D-18 (Fase 4): congelada en la inserción
        fuente="simulado",
    )
    sesion.add(ev)
    sesion.commit()
    return ev.id


def _crear_caso(
    sesion: Session,
    evento_id: int,
    catalogo: dict,
    estado: str = "en_curso",
    fecha_objetivo: date | None = None,
) -> int:
    """Decisión VIGENTE por sesión directa (el nacimiento en_curso por API es
    la enmienda D-05 de Task 3)."""
    decision = Decision(
        evento_id=evento_id,
        version=1,
        estado=estado,
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
        fecha_objetivo=fecha_objetivo,
    )
    sesion.add(decision)
    sesion.commit()
    return decision.id


@pytest.fixture
def evento(sesion_prueba: Session) -> int:
    """Evento nearness artesanal en su propia intersección (patrón de
    test_decisiones.py — los fixtures NO cruzan módulos de pruebas)."""
    return _crear_evento(sesion_prueba, "Carrera 56 - Calle 9", pet=0.8)


@pytest.fixture
def caso(sesion_prueba: Session, evento: int, catalogo: dict) -> int:
    """Caso en curso con fecha objetivo futura (no vencido) — patrón base."""
    return _crear_caso(sesion_prueba, evento, catalogo, fecha_objetivo=date(2026, 12, 15))


def _post_ejecucion(
    cliente: TestClient,
    decision_id: int,
    fotos: list[tuple[bytes, str, str]] | None = None,
    documento: tuple[bytes, str, str] | None = None,
    **campos,
):
    """POST multipart con los archivos como tuples (contenido, tipo, nombre).

    Los campos con valor None se OMITEN del cuerpo (un "" rompería el parseo
    de fecha de FastAPI)."""
    data = {
        "nota": "Se instaló reductor de velocidad y se pintó la ceja de andén.",
        "fecha_real": "2026-11-20",
    }
    data.update({k: v for k, v in campos.items() if v is not None})
    for clave, valor in campos.items():
        if valor is None:
            data.pop(clave, None)
    archivos = [
        ("fotos", (nombre, contenido, tipo)) for contenido, tipo, nombre in fotos or []
    ]
    if documento is not None:
        contenido_doc, tipo_doc, nombre_doc = documento
        archivos.append(("documento", (nombre_doc, contenido_doc, tipo_doc)))
    return cliente.post(
        f"/api/decisiones/{decision_id}/ejecucion", data=data, files=archivos
    )  # type: ignore[return-value]  # httpx.Response


# ---------------------------------------------------------------- Test 1: EXEC-01 feliz
def test_registro_ejecucion_completo_201_y_transicion_seguimiento(
    cliente: TestClient,
    caso: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    respuesta = _post_ejecucion(
        cliente,
        caso,
        fotos=[
            (PNG_BYTES, "image/png", "antes.png"),
            (JPG_BYTES, "image/jpeg", "despues.jpg"),
        ],
        documento=(PDF_BYTES, "application/pdf", "oficio.pdf"),
        responsable_id=catalogo["responsable_id"],
    )
    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["decision_id"] == caso
    assert cuerpo["nota"].startswith("Se instaló reductor")
    assert cuerpo["fecha_real"] == "2026-11-20"
    assert cuerpo["responsable_id"] == catalogo["responsable_id"]  # D-04
    assert cuerpo["responsable_nombre"] == "Agente de tránsito Uno"  # C-2
    assert len(cuerpo["evidencias"]) == 3  # 2 fotos + 1 documento

    # Los binarios quedan en evidencias_dir con nombre UUID server-side y la
    # BD guarda la ruta relativa (D-03) con la URL servida /media/... .
    rutas_bd = []
    for evidencia in cuerpo["evidencias"]:
        assert evidencia["url_servida"] == f"/media/{evidencia['ruta']}"
        assert evidencia["ruta"].startswith("evidencias/")
        rutas_bd.append(evidencia["ruta"])
        en_disco = evidencias_tmp / evidencia["ruta"].split("/", 1)[1]
        assert en_disco.is_file()
        # Nombre generado server-side: 32 hex + extensión whitelist derivada.
        stem, ext = en_disco.name.rsplit(".", 1)
        assert len(stem) == 32 and all(c in "0123456789abcdef" for c in stem)
    assert sorted(r.rsplit(".", 1)[1] for r in rutas_bd) == ["jpg", "pdf", "png"]
    tipos = {e["tipo"] for e in cuerpo["evidencias"]}
    assert tipos == {"foto", "documento"}

    # D-05/Pitfall 2: la decisión vigente pasa a seguimiento IN-PLACE — sin
    # versión nueva (el historial append-only queda intacto).
    decision = sesion_prueba.get(Decision, caso)
    assert decision.estado == "seguimiento"
    assert sesion_prueba.query(Decision).filter(Decision.evento_id == decision.evento_id).count() == 1

    # La BD registra la ejecución con su próxima revisión sugerida (D-11).
    ejecucion = sesion_prueba.query(Ejecucion).filter(Ejecucion.decision_id == caso).one()
    assert ejecucion.fecha_real == date(2026, 11, 20)
    assert ejecucion.proxima_revision == date(2026, 12, 18)  # +28 días
    assert sesion_prueba.query(Evidencia).filter(Evidencia.ejecucion_id == ejecucion.id).count() == 3


# ---------------------------------------------------------------- Test 2: D-01/D-02 422 con copies
def test_ejecucion_incompleta_422_con_copy_operable(
    cliente: TestClient, caso: int, evidencias_tmp
) -> None:
    una_foto = [(PNG_BYTES, "image/png", "foto.png")]

    sin_foto = _post_ejecucion(cliente, caso, fotos=None)
    assert sin_foto.status_code == 422
    assert "Adjunte al menos una fotografía" in sin_foto.json()["detail"]

    sin_nota = _post_ejecucion(cliente, caso, fotos=una_foto, nota=None)
    assert sin_nota.status_code == 422
    assert "Escriba la nota de ejecución" in sin_nota.json()["detail"]

    sin_fecha = _post_ejecucion(cliente, caso, fotos=una_foto, fecha_real=None)
    assert sin_fecha.status_code == 422
    assert "Indique la fecha real de ejecución" in sin_fecha.json()["detail"]


# ---------------------------------------------------------------- Test 3: T-04-02/T-04-03
def test_archivo_mentiroso_o_excesivo_422(cliente: TestClient, caso: int, evidencias_tmp) -> None:
    # Binario con content-type mentiroso pero magic bytes NO reconocidos.
    mentiroso = _post_ejecucion(
        cliente, caso, fotos=[(MENTIROSO_BYTES, "image/png", "trampa.png")]
    )
    assert mentiroso.status_code == 422
    assert "no es una foto válida" in mentiroso.json()["detail"]

    # Archivo de 10 MB + 1 byte → 422 (lectura acotada, Pitfall 4).
    grande = b"\x89PNG\r\n\x1a\n" + b"\x00" * (10 * 1024 * 1024)
    excesivo = _post_ejecucion(
        cliente, caso, fotos=[(grande, "image/png", "pesada.png")]
    )
    assert excesivo.status_code == 422
    assert "tamaño máximo" in excesivo.json()["detail"]


# ---------------------------------------------------------------- Test 4: máximo 10 archivos
def test_mas_de_diez_archivos_422(cliente: TestClient, caso: int, evidencias_tmp) -> None:
    once = [(PNG_BYTES, "image/png", f"foto{i}.png") for i in range(11)]
    respuesta = _post_ejecucion(cliente, caso, fotos=once)
    assert respuesta.status_code == 422
    assert "Máximo 10 archivos" in respuesta.json()["detail"]


# ---------------------------------------------------------------- Test 5: 409 estado inválido
def test_ejecucion_sobre_caso_ya_ejecutado_409(
    cliente: TestClient, caso: int, evidencias_tmp
) -> None:
    una_foto = [(PNG_BYTES, "image/png", "foto.png")]
    primera = _post_ejecucion(cliente, caso, fotos=una_foto)
    assert primera.status_code == 201, primera.text

    segunda = _post_ejecucion(cliente, caso, fotos=una_foto)
    assert segunda.status_code == 409
    assert "Solo un caso decidido o en curso acepta ejecución" in segunda.json()["detail"]


# ---------------------------------------------------------------- Test 6: D-04 responsable
def test_responsable_inexistente_422(cliente: TestClient, caso: int, evidencias_tmp) -> None:
    respuesta = _post_ejecucion(
        cliente,
        caso,
        fotos=[(PNG_BYTES, "image/png", "foto.png")],
        responsable_id=99999,
    )
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"]


# ---------------------------------------------------------------- Test 7: versión histórica 409
def test_ejecucion_sobre_version_historica_409(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    v1 = _crear_caso(sesion_prueba, evento, catalogo)
    v2 = Decision(
        evento_id=evento,
        version=2,
        estado="en_curso",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
    )
    sesion_prueba.add(v2)
    sesion_prueba.commit()

    historica = _post_ejecucion(cliente, v1, fotos=[(PNG_BYTES, "image/png", "f.png")])
    assert historica.status_code == 409
    assert "Solo la decisión vigente acepta ejecución" in historica.json()["detail"]

    # La vigente (v2) sí acepta la ejecución.
    vigente = _post_ejecucion(
        cliente, v2.id, fotos=[(PNG_BYTES, "image/png", "f.png")]
    )
    assert vigente.status_code == 201, vigente.text


# ---------------------------------------------------------------- Test 8: D-11 sugerencia editable
def test_proxima_revision_sugerida_28_dias_y_editable(
    cliente: TestClient,
    caso: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    una_foto = [(PNG_BYTES, "image/png", "foto.png")]

    sugerida = _post_ejecucion(cliente, caso, fotos=una_foto)
    assert sugerida.status_code == 201, sugerida.text
    assert sugerida.json()["proxima_revision"] == "2026-12-18"  # 2026-11-20 + 28

    # Segundo caso para probar la fecha explícita (D-11: editable).
    otro_evento = _crear_evento(sesion_prueba, "Calle 5 - Carrera 80", pet=1.2)
    otro_caso = _crear_caso(sesion_prueba, otro_evento, catalogo)
    explicita = _post_ejecucion(
        cliente,
        otro_caso,
        fotos=una_foto,
        proxima_revision="2026-12-10",
    )
    assert explicita.status_code == 201, explicita.text
    assert explicita.json()["proxima_revision"] == "2026-12-10"


# ---------------------------------------------------------------- Test 9: seguimiento (EXEC-03)
def test_seguimiento_computados_filtros_conteos_y_paginacion(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    # A: vencido (fecha objetivo pasada, sin ejecución).
    caso_vencido = _crear_caso(
        sesion_prueba, evento, catalogo, fecha_objetivo=date(2026, 11, 1)
    )
    # B: en curso a tiempo (fecha futura).
    caso_a_tiempo = _crear_caso(
        sesion_prueba,
        _crear_evento(sesion_prueba, "Calle 5 - Carrera 80", pet=1.2),
        catalogo,
        fecha_objetivo=date(2026, 12, 30),
    )
    # C: ejecutado (seguimiento) — deja de estar vencido solo (D-09).
    caso_ejecutado = _crear_caso(
        sesion_prueba,
        _crear_evento(sesion_prueba, "Carrera 100 - Calle 15", pet=2.0),
        catalogo,
        fecha_objetivo=date(2026, 12, 1),
    )
    ejecutado = _post_ejecucion(
        cliente, caso_ejecutado, fotos=[(PNG_BYTES, "image/png", "f.png")]
    )
    assert ejecutado.status_code == 201, ejecutado.text

    lista = cliente.get("/api/seguimiento")
    assert lista.status_code == 200, lista.text
    cuerpo = lista.json()
    assert cuerpo["total"] == 3
    assert cuerpo["offset"] == 0 and cuerpo["limit"] == 100
    # KPI del conjunto completo (D-10) — el cliente nunca los deriva.
    assert cuerpo["conteos"] == {
        "en_curso": 2,
        "seguimiento": 1,
        "vencidos": 1,
        "cerrados": 0,
    }

    filas = {f["decision_id"]: f for f in cuerpo["filas"]}
    vencida = filas[caso_vencido]
    assert vencida["es_vencida"] is True
    assert vencida["dias_vencido"] == (date.today() - date(2026, 11, 1)).days
    assert vencida["estado"] == "en_curso"
    assert vencida["estado_etiqueta"] == "En curso"
    assert vencida["interseccion_nombre"] == "Carrera 56 - Calle 9"
    assert vencida["recomendacion_titulo"] == "Ajustar el temporizador del semáforo"
    assert vencida["responsable_nombre"] == "Agente de tránsito Uno"
    assert vencida["fecha_real_ejecucion"] is None

    a_tiempo = filas[caso_a_tiempo]
    assert a_tiempo["es_vencida"] is False and a_tiempo["dias_vencido"] is None

    ejecutado_fila = filas[caso_ejecutado]
    # D-09: al ejecutarse deja de estar vencido; D-11: próxima revisión viaja.
    assert ejecutado_fila["es_vencida"] is False
    assert ejecutado_fila["estado"] == "seguimiento"
    assert ejecutado_fila["estado_etiqueta"] == "Seguimiento"
    assert ejecutado_fila["fecha_real_ejecucion"] == "2026-11-20"
    assert ejecutado_fila["proxima_revision"] == "2026-12-18"

    # Orden estable: fecha objetivo ascendente con nulos al final, luego id.
    orden = [f["decision_id"] for f in cuerpo["filas"]]
    assert orden == [caso_vencido, caso_ejecutado, caso_a_tiempo]

    # Filtro por estado (D-10).
    en_curso = cliente.get("/api/seguimiento", params={"estado": "en_curso"})
    assert en_curso.json()["total"] == 2
    # Filtro rápido "solo vencidos" (D-10).
    vencidos = cliente.get("/api/seguimiento", params={"solo_vencidos": "true"})
    assert vencidos.json()["total"] == 1
    assert vencidos.json()["filas"][0]["decision_id"] == caso_vencido
    # Los conteos NO cambian con los filtros (son del tablero).
    assert vencidos.json()["conteos"]["seguimiento"] == 1

    # Paginación offset/limit.
    paginada = cliente.get("/api/seguimiento", params={"offset": 1, "limit": 1})
    assert paginada.json()["total"] == 3
    assert [f["decision_id"] for f in paginada.json()["filas"]] == [caso_ejecutado]


# ---------------------------------------------------------------- Test 10: matriz D-09 (anulada)
def test_anulada_con_fecha_pasada_no_es_vencida(
    cliente: TestClient, evento: int, catalogo: dict, sesion_prueba: Session
) -> None:
    _crear_caso(
        sesion_prueba,
        evento,
        catalogo,
        estado="anulada",
        fecha_objetivo=date(2026, 10, 1),  # pasada — pero ANULADA no es vencida
    )
    lista = cliente.get("/api/seguimiento")
    assert lista.status_code == 200, lista.text
    cuerpo = lista.json()
    assert cuerpo["total"] == 1
    fila = cuerpo["filas"][0]
    assert fila["estado"] == "anulada"
    assert fila["estado_etiqueta"] == "Anulada"
    assert fila["es_vencida"] is False
    assert fila["dias_vencido"] is None
    assert cuerpo["conteos"]["vencidos"] == 0

    vencidos = cliente.get("/api/seguimiento", params={"solo_vencidos": "true"})
    assert vencidos.json()["total"] == 0


# ================================================================ Task 3: cierre (D-05..D-08)
def _post_cierre(cliente: TestClient, decision_id: int, cerrada_por_id: int, **campos):
    cuerpo = {"cerrada_por_id": cerrada_por_id}
    cuerpo.update({k: v for k, v in campos.items() if v is not None})
    return cliente.post(f"/api/decisiones/{decision_id}/cierre", json=cuerpo)


# ---------------------------------------------------------------- Test 11 (a): cierre válido → 200
def test_cierre_valido_desde_seguimiento_200_con_auditoria(
    cliente: TestClient,
    caso: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    _post_ejecucion(cliente, caso, fotos=[(PNG_BYTES, "image/png", "f.png")])

    # D-06: cierra una identidad DISTINTA del ejecutor; D-08: con observaciones.
    respuesta = _post_cierre(
        cliente,
        caso,
        catalogo["cerrador_id"],
        observaciones="La intervención atacó la causa correctamente.",
    )
    assert respuesta.status_code == 200, respuesta.text  # actualización, no creación
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "cerrada"
    assert cuerpo["estado_etiqueta"] == "Cerrada"
    assert cuerpo["cerrada_por_id"] == catalogo["cerrador_id"]
    assert cuerpo["cerrada_por_nombre"] == "Coordinadora de cierre Tres"
    assert cuerpo["fecha_cierre"] is not None
    assert cuerpo["observaciones_cierre"].startswith("La intervención")

    # Auditoría persistida en la fila vigente (D-08, in-place — Pitfall 2).
    decision = sesion_prueba.get(Decision, caso)
    assert decision.estado == "cerrada"
    assert decision.cerrada_por_id == catalogo["cerrador_id"]
    assert decision.fecha_cierre is not None

    # Sin observaciones → None (D-08: la nota al cerrar es OPCIONAL).
    otro_evento = _crear_evento(sesion_prueba, "Calle 5 - Carrera 80", pet=1.2)
    otro_caso = _crear_caso(sesion_prueba, otro_evento, catalogo)
    _post_ejecucion(cliente, otro_caso, fotos=[(PNG_BYTES, "image/png", "f.png")])
    sin_notas = _post_cierre(cliente, otro_caso, catalogo["cerrador_id"])
    assert sin_notas.status_code == 200, sin_notas.text
    assert sin_notas.json()["observaciones_cierre"] is None


# ---------------------------------------------------------------- Test 12 (b): 409 estados
def test_cierre_desde_estados_invalidos_409(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    # Desde en_curso (sin ejecución registrada) → 409 operable.
    caso = _crear_caso(sesion_prueba, evento, catalogo)
    prematuro = _post_cierre(cliente, caso, catalogo["cerrador_id"])
    assert prematuro.status_code == 409
    assert "Solo un caso en seguimiento puede cerrarse" in prematuro.json()["detail"]

    # Desde anulada → 409 operable.
    anulado = _crear_caso(
        sesion_prueba,
        _crear_evento(sesion_prueba, "Calle 5 - Carrera 80", pet=1.2),
        catalogo,
        estado="anulada",
    )
    de_anulada = _post_cierre(cliente, anulado, catalogo["cerrador_id"])
    assert de_anulada.status_code == 409
    assert "Solo un caso en seguimiento puede cerrarse" in de_anulada.json()["detail"]


# ---------------------------------------------------------------- Test 13 (c): 422 identidad
def test_cierre_persona_inexistente_422(
    cliente: TestClient, caso: int, sesion_prueba: Session, evidencias_tmp
) -> None:
    _post_ejecucion(cliente, caso, fotos=[(PNG_BYTES, "image/png", "f.png")])
    respuesta = _post_cierre(cliente, caso, 99999)
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"]


# ---------------------------------------------------------------- Test 14 (d): tras el cierre
def test_tras_cierre_el_conteo_cerrados_sube(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    caso = _crear_caso(sesion_prueba, evento, catalogo)
    _post_ejecucion(cliente, caso, fotos=[(PNG_BYTES, "image/png", "f.png")])
    _post_cierre(cliente, caso, catalogo["cerrador_id"])

    # El seguimiento sigue mostrando la vigente (ahora cerrada) y el KPI sube.
    lista = cliente.get("/api/seguimiento")
    assert lista.status_code == 200, lista.text
    cuerpo = lista.json()
    assert cuerpo["total"] == 1
    assert cuerpo["filas"][0]["estado"] == "cerrada"
    assert cuerpo["conteos"]["cerrados"] == 1
    assert cuerpo["conteos"]["seguimiento"] == 0

    # El filtro de activos ya no lo lista.
    activos = cliente.get("/api/seguimiento", params={"estado": "en_curso"})
    assert activos.json()["total"] == 0


# ---------------------------------------------------------------- Test 15 (e): D-07 re-intervención
def test_reintervencion_crea_version_nueva_en_curso(
    cliente: TestClient,
    evento: int,
    catalogo: dict,
    sesion_prueba: Session,
    evidencias_tmp,
) -> None:
    caso = _crear_caso(sesion_prueba, evento, catalogo)
    _post_ejecucion(cliente, caso, fotos=[(PNG_BYTES, "image/png", "f.png")])

    # D-07: "Requiere nueva intervención" NO tiene endpoint propio — es el
    # POST de decisión de Fase 3 sobre el mismo evento (v2, nace en_curso).
    nueva = cliente.post(
        f"/api/eventos/{evento}/decisiones",
        json={
            "estado": "en_curso",
            "recomendacion_id": catalogo["recomendacion_id"],
            "responsable_id": catalogo["responsable_id"],
            "registrado_por_id": catalogo["registrado_por_id"],
            "fecha_objetivo": "2026-12-20",
        },
    )
    assert nueva.status_code == 201, nueva.text
    assert nueva.json()["version"] == 2
    assert nueva.json()["estado"] == "en_curso"

    # El seguimiento muestra la VIGENTE nueva (el caso vuelve a estar encargado).
    lista = cliente.get("/api/seguimiento")
    filas = lista.json()["filas"]
    assert len(filas) == 1
    assert filas[0]["decision_id"] == nueva.json()["id"]
    assert filas[0]["version"] == 2
    assert filas[0]["estado"] == "en_curso"
    # La v1 ejecutada conserva su ejecución en el historial (append-only).
    assert sesion_prueba.query(Ejecucion).filter(Ejecucion.decision_id == caso).count() == 1


# ---------------------------------------------------------------- Test 16 (f): detalle con evidencia
def test_detalle_evento_expone_ejecucion_y_evidencias(
    cliente: TestClient, caso: int, sesion_prueba: Session, evidencias_tmp
) -> None:
    detalle_sin_ejecucion = cliente.get(f"/api/eventos/{_evento_de_caso(sesion_prueba, caso)}")
    assert detalle_sin_ejecucion.status_code == 200
    assert detalle_sin_ejecucion.json()["ejecucion"] is None

    _post_ejecucion(
        cliente,
        caso,
        fotos=[(PNG_BYTES, "image/png", "f.png")],
        documento=(PDF_BYTES, "application/pdf", "oficio.pdf"),
    )
    evento_id = _evento_de_caso(sesion_prueba, caso)
    detalle = cliente.get(f"/api/eventos/{evento_id}")
    assert detalle.status_code == 200, detalle.text
    ejecucion = detalle.json()["ejecucion"]
    assert ejecucion is not None
    assert ejecucion["nota"].startswith("Se instaló reductor")
    assert ejecucion["fecha_real"] == "2026-11-20"
    assert ejecucion["proxima_revision"] == "2026-12-18"
    assert ejecucion["responsable_nombre"] == "Agente de tránsito Uno"
    assert len(ejecucion["evidencias"]) == 2
    for evidencia in ejecucion["evidencias"]:
        assert evidencia["url_servida"] == f"/media/{evidencia['ruta']}"
        assert evidencia["url_servida"].startswith("/media/evidencias/")


# ---------------------------------------------------------------- Test 17 (g): D-06 no juez y parte
def test_cierre_con_el_mismo_ejecutor_409_no_juez_y_parte(
    cliente: TestClient, caso: int, catalogo: dict, sesion_prueba: Session, evidencias_tmp
) -> None:
    _post_ejecucion(
        cliente,
        caso,
        fotos=[(PNG_BYTES, "image/png", "f.png")],
        responsable_id=catalogo["responsable_id"],
    )
    # El ejecutor intenta cerrar SU propia ejecución → 409 operable.
    respuesta = _post_cierre(cliente, caso, catalogo["responsable_id"])
    assert respuesta.status_code == 409
    assert "no juez y parte" in respuesta.json()["detail"]

    # El caso sigue en seguimiento (no quedó cerrado por el guard).
    assert sesion_prueba.get(Decision, caso).estado == "seguimiento"


# ---------------------------------------------------------------- Test 18 (h): cierre sobre histórica
def test_cierre_sobre_version_historica_409(
    cliente: TestClient, evento: int, catalogo: dict, sesion_prueba: Session, evidencias_tmp
) -> None:
    v1 = _crear_caso(sesion_prueba, evento, catalogo)
    v2 = Decision(
        evento_id=evento,
        version=2,
        estado="en_curso",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
    )
    sesion_prueba.add(v2)
    sesion_prueba.commit()

    respuesta = _post_cierre(cliente, v1, catalogo["cerrador_id"])
    assert respuesta.status_code == 409
    assert "Solo la decisión vigente acepta ejecución/cierre" in respuesta.json()["detail"]


# ---------------------------------------------------------------- helpers de Task 3
def _evento_de_caso(sesion: Session, decision_id: int) -> int:
    decision = sesion.get(Decision, decision_id)
    assert decision is not None
    return decision.evento_id
