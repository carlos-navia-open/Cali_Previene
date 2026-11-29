"""Pruebas del seed de catálogos (REC-01/REC-02, D-11..D-14).

El lifespan siembra el catálogo al levantar la app: rango acordado (6–8
causas × 2–3 recomendaciones), campos REC-02 completos, idempotencia e
integridad referencial. Las pruebas de test_decisiones.py filtran por sus
propias filas y siguen verdes con el seed activo.
"""
from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    CausaProbable,
    EventoNearness,
    Persona,
    RecomendacionCatalogo,
)
from app.services.priorizacion import banda_de
from app.services.seed_catalogos import CAUSAS_SEMILLA, sembrar_catalogos

CAMPOS_REC02 = (
    "titulo",
    "tipo_intervencion",
    "riesgo_que_ataca",
    "descripcion",
    "responsable_tipico",
    "plazo_tipico",
    "prerrequisitos",
    "requiere_apoyo_externo",
)


def test_seed_crea_rango_acordado_con_campos_completos(
    cliente: TestClient, sesion_prueba: Session
) -> None:
    # El lifespan del TestClient ya sembró: el catálogo vive en la BD.
    causas = sesion_prueba.scalars(select(CausaProbable)).all()
    assert len(causas) == len(CAUSAS_SEMILLA)
    assert 6 <= len(causas) <= 8
    assert {c.nombre for c in causas} == set(CAUSAS_SEMILLA)

    recomendaciones = sesion_prueba.scalars(select(RecomendacionCatalogo)).all()
    assert len(recomendaciones) >= 12  # 8 causas × 2–3 ítems

    por_causa: dict[int, int] = {}
    for rec in recomendaciones:
        por_causa[rec.causa_probable_id] = por_causa.get(rec.causa_probable_id, 0) + 1
        # Todos los campos de REC-02 poblados y en lenguaje claro (D-14).
        for campo in CAMPOS_REC02:
            valor = getattr(rec, campo)
            assert valor is not None, f"campo REC-02 vacío: {campo}"
            if isinstance(valor, str):
                assert len(valor) >= 3, f"campo REC-02 demasiado corto: {campo}"
        assert len(rec.descripcion) >= 20  # descripción clara, no una palabra suelta
    # 2–3 recomendaciones por causa (D-12).
    assert all(2 <= conteo <= 3 for conteo in por_causa.values())


def test_seed_es_idempotente(
    cliente: TestClient, sesion_prueba: Session
) -> None:
    causas_antes = sesion_prueba.query(CausaProbable).count()
    recs_antes = sesion_prueba.query(RecomendacionCatalogo).count()
    personas_antes = sesion_prueba.query(Persona).count()
    assert causas_antes > 0  # el lifespan ya sembró al levantar el cliente

    # Segunda ejecución del seed (equivale a un reinicio de la app).
    sembrar_catalogos(sesion_prueba)

    assert sesion_prueba.query(CausaProbable).count() == causas_antes
    assert sesion_prueba.query(RecomendacionCatalogo).count() == recs_antes
    assert sesion_prueba.query(Persona).count() == personas_antes


def test_integridad_referencial_del_seed(cliente: TestClient, sesion_prueba: Session) -> None:
    # Toda recomendación referencia una causa existente (FK íntegra).
    ids_causas = {c.id for c in sesion_prueba.scalars(select(CausaProbable)).all()}
    for rec in sesion_prueba.scalars(select(RecomendacionCatalogo)).all():
        assert rec.causa_probable_id in ids_causas

    # Toda constante de causa con nombre está agregada en CAUSAS_SEMILLA
    # (fuente única que importará la regla de 03-02).
    import app.services.seed_catalogos as modulo

    constantes = {
        getattr(modulo, nombre)
        for nombre in dir(modulo)
        if nombre.startswith("CAUSE_")
    }
    assert constantes == set(CAUSAS_SEMILLA)


def test_personas_sembradas_con_roles_validos(
    cliente: TestClient, sesion_prueba: Session
) -> None:
    personas = sesion_prueba.scalars(select(Persona)).all()
    assert len(personas) >= 2
    nombres = {p.nombre for p in personas}
    assert len(nombres) == len(personas)  # nombres únicos
    for persona in personas:
        assert persona.rol in ("decision", "ejecucion")
    roles = {p.rol for p in personas}
    assert roles == {"decision", "ejecucion"}


# =====================================================================
# 03-02 Task 1: pipeline de causa (generador → BD con get-or-create)
# =====================================================================
@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada (patrón de test_ingesta.py)."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente


def test_eventos_cargados_traen_causa_probable_poblada(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 1: la regla demostrativa deja causa_probable_id en los eventos —
    con al menos 2 causas distintas en el dataset."""
    from sqlalchemy import func

    con_causa = int(
        sesion_prueba.scalar(
            select(func.count(EventoNearness.id)).where(
                EventoNearness.causa_probable_id.is_not(None)
            )
        )
        or 0
    )
    total = int(sesion_prueba.scalar(select(func.count(EventoNearness.id))) or 0)
    assert total > 0
    assert con_causa == total  # TODOS los eventos simulados traen causa

    causas_distintas = {
        causa_id
        for (causa_id,) in sesion_prueba.execute(
            select(EventoNearness.causa_probable_id).distinct()
        ).all()
        if causa_id is not None
    }
    assert len(causas_distintas) >= 2


def test_get_or_create_no_duplica_causas_del_seed(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 2: cargar la fuente NO crea filas de causa nuevas — el catálogo
    sembrado por 03-01 se reutiliza por nombre (get-or-create)."""
    assert sesion_prueba.query(CausaProbable).count() == len(CAUSAS_SEMILLA)


def test_franja_de_hora_usa_las_mismas_fronteras_de_franjas() -> None:
    """Test 3: fronteras idénticas a FRANJAS — mañana 6–12, tarde 12–18,
    noche 18–6 cruzando medianoche."""
    from app.services.priorizacion import franja_de_hora

    assert franja_de_hora(6) == "manana"
    assert franja_de_hora(11) == "manana"
    assert franja_de_hora(12) == "tarde"
    assert franja_de_hora(17) == "tarde"
    assert franja_de_hora(18) == "noche"
    assert franja_de_hora(23) == "noche"
    assert franja_de_hora(0) == "noche"
    assert franja_de_hora(5) == "noche"


def test_regla_del_generador_solo_asigna_causas_del_seed() -> None:
    """Test 4: coherencia regla↔seed — toda causa asignable por la regla
    pertenece a CAUSAS_SEMILLA (sin strings duplicados ni causas huérfanas)."""
    from app.services.generador import causa_para
    from app.services.seed_catalogos import (
        CAUSE_ILUMINACION,
        CAUSE_PRIORIDAD,
        CAUSE_VELOCIDAD,
    )

    # Partición completa de horas (0..23) y actores de la regla → causas del seed.
    for hora in range(24):
        for actor in ("Motocicleta", "Automóvil", "Camión", "Bus", "Van", "Bicicleta", "Peatón"):
            assert causa_para(actor, hora) in set(CAUSAS_SEMILLA)

    # La regla de partida es la aprobada: Motocicleta y Peatón → Prioridad de
    # vía (el peatón invadido no cedió el paso, ajuste 1 del 2026-11-26);
    # noche → Iluminación; resto → Velocidad.
    assert causa_para("Motocicleta", 13) == CAUSE_PRIORIDAD
    # Hora 13 = franja mediodía: aísla la regla del actor de la de iluminación.
    assert causa_para("Peatón", 13) == CAUSE_PRIORIDAD
    assert causa_para("Automóvil", 22) == CAUSE_ILUMINACION
    assert causa_para("Automóvil", 13) == CAUSE_VELOCIDAD


# =====================================================================
# 03-02 Task 2: detalle del evento + catálogos de causas y personas
# =====================================================================
def test_detalle_del_evento_con_causa_sugerida_y_recomendaciones(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 1: 200 con causa_sugerida y recomendaciones SOLO de esa causa."""
    evento = (
        sesion_prueba.query(EventoNearness)
        .filter(EventoNearness.causa_probable_id.is_not(None))
        .first()
    )
    assert evento is not None

    respuesta = cliente_con_datos.get(f"/api/eventos/{evento.id}")
    assert respuesta.status_code == 200
    detalle = respuesta.json()

    assert detalle["id"] == evento.id
    assert detalle["causa_sugerida"]["id"] == evento.causa_probable_id
    assert detalle["causa_sugerida"]["nombre"]
    assert len(detalle["recomendaciones"]) >= 2  # 2–3 por causa (D-12)
    for rec in detalle["recomendaciones"]:
        for campo in CAMPOS_REC02:
            assert campo in rec, f"falta el campo REC-02 '{campo}'"
        assert rec["causa_probable_id"] == evento.causa_probable_id


def test_detalle_con_causa_id_distinta_mantiene_causa_sugerida(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 2: ?causa_id=X sirve recomendaciones de X y causa_sugerida NO cambia."""
    evento = (
        sesion_prueba.query(EventoNearness)
        .filter(EventoNearness.causa_probable_id.is_not(None))
        .first()
    )
    otra_causa = (
        sesion_prueba.query(CausaProbable)
        .filter(CausaProbable.id != evento.causa_probable_id)
        .first()
    )
    assert otra_causa is not None

    respuesta = cliente_con_datos.get(
        f"/api/eventos/{evento.id}", params={"causa_id": otra_causa.id}
    )
    assert respuesta.status_code == 200
    detalle = respuesta.json()
    assert detalle["causa_sugerida"]["id"] == evento.causa_probable_id  # intacta
    assert len(detalle["recomendaciones"]) >= 1
    assert all(r["causa_probable_id"] == otra_causa.id for r in detalle["recomendaciones"])


def test_detalle_de_evento_sin_causa(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 3: evento sin causa → causa_sugerida null y recomendaciones vacías."""
    from datetime import datetime as dt

    from app.models import ActorVial, Interseccion

    inter = Interseccion(nombre="Intersección sin causa")
    actor = ActorVial(nombre="Actor sin causa", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=dt(2026, 10, 5, 10, 0),
        pet_segundos=2.0,
        actor_principal_id=actor.id,
        banda=banda_de(2.0),  # D-18 (Fase 4): congelada en la inserción
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.commit()

    respuesta = cliente_con_datos.get(f"/api/eventos/{ev.id}")
    assert respuesta.status_code == 200
    detalle = respuesta.json()
    assert detalle["causa_sugerida"] is None
    assert detalle["recomendaciones"] == []


def test_detalle_404_evento_y_causa_inexistentes(cliente_con_datos: TestClient) -> None:
    """Test 4: 404 con detail en español para evento y causa inexistentes."""
    sin_evento = cliente_con_datos.get("/api/eventos/999999")
    assert sin_evento.status_code == 404
    assert sin_evento.json()["detail"] == "Evento no encontrado"

    evento = cliente_con_datos.get("/api/eventos", params={"limit": 1}).json()["eventos"][0]
    con_causa_fantasma = cliente_con_datos.get(
        f"/api/eventos/{evento['id']}", params={"causa_id": 999999}
    )
    assert con_causa_fantasma.status_code == 404
    assert con_causa_fantasma.json()["detail"]


def test_catalogos_personas_y_causas(cliente: TestClient) -> None:
    """Test 5: GET /api/personas con/sin filtro de rol y GET /api/causas completo."""
    ejecutores = cliente.get("/api/personas", params={"rol": "ejecucion"})
    assert ejecutores.status_code == 200
    assert ejecutores.json()
    assert all(p["rol"] == "ejecucion" for p in ejecutores.json())

    decisores = cliente.get("/api/personas", params={"rol": "decision"})
    assert decisores.status_code == 200
    assert all(p["rol"] == "decision" for p in decisores.json())

    todas = cliente.get("/api/personas")
    assert todas.status_code == 200
    assert len(todas.json()) == len(ejecutores.json()) + len(decisores.json())

    causas = cliente.get("/api/causas")
    assert causas.status_code == 200
    assert 6 <= len(causas.json()) <= 8
    assert {c["nombre"] for c in causas.json()} == set(CAUSAS_SEMILLA)


def test_detalle_incluye_explicacion_y_historial_de_decisiones(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 6: explicación repetible (banda, criterio, recurrencia, periodo,
    limitaciones, es_simulado) + historial de decisiones ordenado por versión."""
    from app.models import Decision

    evento = (
        sesion_prueba.query(EventoNearness)
        .filter(EventoNearness.causa_probable_id.is_not(None))
        .first()
    )
    respuesta = cliente_con_datos.get(f"/api/eventos/{evento.id}")
    detalle = respuesta.json()

    assert detalle["banda"] in ("critico", "alto", "moderado")
    assert detalle["criterio"]
    assert detalle["recurrencia_critica"] >= 0
    assert detalle["periodo"]
    assert detalle["limitaciones"]
    assert detalle["es_simulado"] is True

    # Historial vacío antes de decidir; con decisiones, ordenado por versión.
    assert detalle["decisiones"] == []
    responsable = sesion_prueba.query(Persona).filter(Persona.rol == "ejecucion").first()
    registrador = sesion_prueba.query(Persona).filter(Persona.rol == "decision").first()
    primera = cliente_con_datos.post(
        f"/api/eventos/{evento.id}/decisiones",
        json={
            "estado": "en_curso",  # nacimiento en_curso (enmienda D-05)
            "recomendacion_id": detalle["recomendaciones"][0]["id"],
            "responsable_id": responsable.id,
            "registrado_por_id": registrador.id,
        },
    )
    assert primera.status_code == 201, primera.text
    segunda = cliente_con_datos.post(
        f"/api/eventos/{evento.id}/decisiones",
        json={
            "estado": "en_curso",  # nacimiento en_curso (enmienda D-05)
            "texto_final": "Segunda versión de la decisión",
            "responsable_id": responsable.id,
            "registrado_por_id": registrador.id,
        },
    )
    assert segunda.status_code == 201, segunda.text

    detalle_2 = cliente_con_datos.get(f"/api/eventos/{evento.id}").json()
    versiones = [d["version"] for d in detalle_2["decisiones"]]
    assert versiones == [1, 2]  # ordenado por versión (D-07)
    assert detalle_2["decisiones"][0]["estado_etiqueta"] == "En curso"  # enmienda D-05


def test_detalle_trae_franja_interseccion_y_actores_resueltos(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """Test 7 (checker): franja coherente con franja_de_hora (fronteras de
    FRANJAS compartidas), interseccion_nombre y nombres de actores resueltos."""
    from datetime import datetime as dt

    from app.models import ActorVial, Interseccion
    from app.services.priorizacion import franja_de_hora

    inter = (
        sesion_prueba.query(Interseccion)
        .filter(Interseccion.nombre == "Calle 9 - Carrera 50")
        .first()
    )
    if inter is None:
        inter = Interseccion(nombre="Calle 9 - Carrera 50")
        sesion_prueba.add(inter)
        sesion_prueba.flush()
    principal = ActorVial(nombre="Automóvil de prueba", peso_relativo=1.0)
    secundario = ActorVial(nombre="Bus de prueba", peso_relativo=2.0)
    sesion_prueba.add_all([inter, principal, secundario])
    sesion_prueba.flush()
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=dt(2026, 10, 5, 22, 30),  # 22 h → noche
        pet_segundos=0.5,
        actor_principal_id=principal.id,
        actor_secundario_id=secundario.id,
        banda=banda_de(0.5),  # D-18 (Fase 4)
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.commit()

    detalle = cliente_con_datos.get(f"/api/eventos/{ev.id}").json()
    assert detalle["franja"] == franja_de_hora(22) == "noche"
    assert detalle["interseccion_nombre"] == "Calle 9 - Carrera 50"
    assert detalle["actor_principal_nombre"] == "Automóvil de prueba"
    assert detalle["actor_secundario_nombre"] == "Bus de prueba"
    assert detalle["video_url"] is None or detalle["video_url"].startswith("/media/")
    assert detalle["fuente"]


def test_decisiones_siguen_verdes_con_seed_activo(
    cliente: TestClient, sesion_prueba: Session
) -> None:
    """Con el seed activo, las pruebas de Task 1 filtran por SUS filas (no por
    conteos globales): un POST sobre un evento artesanal sigue respondiendo 201."""
    from app.models import ActorVial, Decision, EventoNearness, Interseccion

    inter = Interseccion(nombre="Intersección de prueba seed")
    actor = ActorVial(nombre="Motocicleta de prueba", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 20, 7, 0),
        pet_segundos=0.9,
        actor_principal_id=actor.id,
        banda=banda_de(0.9),  # D-18 (Fase 4)
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.commit()

    responsable = (
        sesion_prueba.query(Persona).filter(Persona.rol == "ejecucion").first()
    )
    registrador = sesion_prueba.query(Persona).filter(Persona.rol == "decision").first()
    rec = sesion_prueba.query(RecomendacionCatalogo).first()

    respuesta = cliente.post(
        f"/api/eventos/{ev.id}/decisiones",
        json={
            "estado": "en_curso",  # nacimiento en_curso (enmienda D-05)
            "recomendacion_id": rec.id,
            "responsable_id": responsable.id,
            "registrado_por_id": registrador.id,
        },
    )
    assert respuesta.status_code == 201, respuesta.text
    filas = sesion_prueba.query(Decision).filter(Decision.evento_id == ev.id).all()
    assert len(filas) == 1
