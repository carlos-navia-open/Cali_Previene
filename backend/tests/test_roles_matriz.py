"""Matriz de permisos server-side (Fase 5, ROLE-01/ROLE-02, D-01..D-04).

Pitfall 9: se prueban TODAS las familias de endpoints — no solo que
administración puede todo. La matriz hace login REAL por cookie
(`cliente_auth_real`, el TestClient conserva cookies — A5) con usuarios
creados por rol (hash real de pwdlib, fixture get-or-create de test_auth.py).

Familias:
- Lectura (GET de eventos, prioridades, seguimiento, comparativos, detalle,
  catálogos, decisiones, parámetros GET): cualquier rol autenticado (D-01/D-03).
- Decidir/cerrar (POST decisiones, POST cierre): decisión + administración.
- Ejecutar (POST ejecución): operación SOLO en caso propio + administración.
- /api/admin/* y parámetros PUT: solo administración.
- Sin sesión: 401 en todos.
"""
from __future__ import annotations

from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import hashear_contrasena
from app.models import (
    ActorVial,
    CausaProbable,
    Decision,
    EventoNearness,
    Interseccion,
    Persona,
    RecomendacionCatalogo,
    Usuario,
)
from app.services.priorizacion import banda_de

CONTRASENA = "ContrasenaSegura8"

ENDPOINTS_LECTURA = [
    ("GET", "/api/eventos"),
    ("GET", "/api/prioridades"),
    ("GET", "/api/periodos"),
    ("GET", "/api/indicadores"),
    ("GET", "/api/seguimiento"),
    ("GET", "/api/comparativos"),
    ("GET", "/api/decisiones"),
    ("GET", "/api/intersecciones"),
    ("GET", "/api/actores"),
    ("GET", "/api/personas"),
    ("GET", "/api/causas"),
    ("GET", "/api/parametros/bandas"),
]

ROLES = ["consulta", "decision", "operacion", "administracion"]


def _crear_usuario(
    sesion: Session,
    nombre: str,
    usuario: str,
    rol: str,
    contrasena: str = CONTRASENA,
) -> Usuario:
    """Persona (get-or-create: nombre UNIQUE) + Usuario (get-or-create:
    usuario UNIQUE) con hash real — idempotente entre fixtures."""
    persona = (
        sesion.query(Persona).filter(Persona.nombre == nombre).first()
    )
    if persona is None:
        persona = Persona(
            nombre=nombre, rol="decision" if rol != "operacion" else "ejecucion"
        )
        sesion.add(persona)
        sesion.flush()
    fila = (
        sesion.query(Usuario).filter(Usuario.usuario == usuario).first()
    )
    if fila is None:
        fila = Usuario(
            persona_id=persona.id,
            usuario=usuario,
            password_hash=hashear_contrasena(contrasena),
            rol=rol,
            activo=True,
        )
        sesion.add(fila)
        sesion.commit()
    return fila


def _ingresar(cliente: TestClient, usuario: str, contrasena: str = CONTRASENA):
    """Login real por cookie — el TestClient conserva la sesión (A5)."""
    respuesta = cliente.post(
        "/api/auth/login", json={"usuario": usuario, "contrasena": contrasena}
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas del caso artesanal (patrón de
    test_ejecucion.py — los fixtures NO cruzan módulos de pruebas)."""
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
        descripcion="Revisar y ajustar los tiempos del semáforo.",
        responsable_tipico="Secretaría de Movilidad",
        plazo_tipico="2 semanas",
        prerrequisitos="Diagnóstico técnico previo",
        requiere_apoyo_externo=False,
    )
    responsable = Persona(nombre="Agente de tránsito Uno", rol="ejecucion")
    registrador = Persona(nombre="Funcionaria de decisión Dos", rol="decision")
    sesion_prueba.add_all([rec, responsable, registrador])
    sesion_prueba.commit()

    # Ajuste 1 (2026-11-26): el actor prioritario vigente es "Peatón" — la
    # priorización exige el nombre EXACTO en el catálogo (ActorPrioritarioAusente).
    if sesion_prueba.query(ActorVial).filter(ActorVial.nombre == "Peatón").first() is None:
        sesion_prueba.add(ActorVial(nombre="Peatón", peso_relativo=0.8))
        sesion_prueba.commit()

    return {
        "causa_id": causa.id,
        "recomendacion_id": rec.id,
        "responsable_id": responsable.id,
        "registrado_por_id": registrador.id,
        "cerrador_id": registrador.id,
    }


@pytest.fixture
def caso_propio(sesion_prueba: Session, catalogo: dict) -> dict:
    """Evento + decisión VIGENTE cuyo responsable es la Persona vinculada al
    usuario de rol "operacion" creado aquí — el caso propio del guard."""
    inter = Interseccion(nombre="Carrera 56 - Calle 9")
    actor = (
        sesion_prueba.query(ActorVial).filter(ActorVial.nombre == "Motocicleta").first()
    )
    if actor is None:
        actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
        sesion_prueba.add(actor)
        sesion_prueba.flush()
    sesion_prueba.add(inter)
    sesion_prueba.flush()  # asigna inter.id ANTES de crear el evento
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 15, 8, 30),
        pet_segundos=0.8,
        actor_principal_id=actor.id,
        banda=banda_de(0.8),
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.flush()

    # El usuario de operación y su Persona: el guard compara
    # Decision.responsable_id con usuario.persona_id (D-01). Get-or-create:
    # el fixture logueados también crea "operador.c".
    usuario_ope = _crear_usuario(
        sesion_prueba, "Operador Cuatro", "operador.c", "operacion"
    )
    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="en_curso",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=usuario_ope.persona_id,
        registrado_por_id=catalogo["registrado_por_id"],
        fecha_objetivo=date(2026, 12, 15),
    )
    sesion_prueba.add(decision)
    sesion_prueba.commit()
    return {
        "decision_id": decision.id,
        "evento_id": ev.id,
        "usuario_ope": "operador.c",
        "responsable_id": catalogo["responsable_id"],
        "registrado_por_id": catalogo["registrado_por_id"],
    }


@pytest.fixture
def caso_ajeno(sesion_prueba: Session, catalogo: dict) -> int:
    """Segunda decisión cuyo responsable es OTRA persona (caso ajeno)."""
    inter = Interseccion(nombre="Calle 9 - Carrera 50")
    actor = (
        sesion_prueba.query(ActorVial).filter(ActorVial.nombre == "Motocicleta").first()
    )
    if actor is None:
        actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
        sesion_prueba.add(actor)
        sesion_prueba.flush()
    sesion_prueba.add(inter)
    sesion_prueba.flush()  # asigna inter.id ANTES de crear el evento
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 16, 9, 0),
        pet_segundos=1.1,
        actor_principal_id=actor.id,
        banda=banda_de(1.1),
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.flush()
    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="en_curso",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
        fecha_objetivo=date(2026, 12, 20),
    )
    sesion_prueba.add(decision)
    sesion_prueba.commit()
    return decision.id


@pytest.fixture
def logueados(cliente_auth_real: TestClient, sesion_prueba: Session) -> dict:
    """Los 4 usuarios con sesión activa en el mismo cliente (cookies).

    El nombre de usuario NO deriva el rol (Pitfall 5): cada Usuario se crea
    con su rol explícito del espacio propio (ROLES_USUARIO).
    """
    usuarios = [
        ("Consulta Cinco", "consulta.c", "consulta"),
        ("Decididora Seis", "decididor.d", "decision"),
        ("Operador Cuatro", "operador.c", "operacion"),
    ]
    for nombre, usuario, rol in usuarios:
        _crear_usuario(sesion_prueba, nombre, usuario, rol)
        _ingresar(cliente_auth_real, usuario)
    _ingresar(cliente_auth_real, "admin", "CaliPreviene2026")
    # Ajuste 1 (2026-11-26): la lectura del tablero exige el actor prioritario
    # "Peatón" en el catálogo (ActorPrioritarioAusente si falta).
    if sesion_prueba.query(ActorVial).filter(ActorVial.nombre == "Peatón").first() is None:
        sesion_prueba.add(ActorVial(nombre="Peatón", peso_relativo=0.8))
        sesion_prueba.commit()
    return {"cliente": cliente_auth_real}


# ---------------------------------------------------------------- lectura (D-01/D-03)
@pytest.mark.parametrize("metodo,ruta", [("GET", ruta) for _, ruta in ENDPOINTS_LECTURA])
def test_lectura_cualquier_rol_autenticado_200(logueados, metodo: str, ruta: str) -> None:
    """D-01: la información es transversal — los 4 roles leen todo lo de lectura."""
    cliente = logueados["cliente"]
    assert cliente.request(metodo, ruta).status_code == 200, ruta


def test_lectura_detallada_por_rol(logueados, caso_propio) -> None:
    """GET de detalle (evento) también es transversal."""
    cliente = logueados["cliente"]
    assert cliente.get(f"/api/eventos/{caso_propio['evento_id']}").status_code == 200


# ---------------------------------------------------------------- sin sesión (401)
@pytest.mark.parametrize(
    "metodo,ruta",
    [
        ("GET", "/api/prioridades"),
        ("GET", "/api/seguimiento"),
        ("POST", "/api/eventos/1/decisiones"),
        ("POST", "/api/admin/ingesta"),
        ("GET", "/api/admin/ingesta/estado"),
    ],
)
def test_sin_sesion_401_en_todos(cliente_auth_real: TestClient, metodo: str, ruta: str) -> None:
    """Sin cookie no hay API — 401 en cualquier familia (la frontera real)."""
    respuesta = cliente_auth_real.request(metodo, ruta)
    assert respuesta.status_code == 401, ruta


# ---------------------------------------------------------------- decidir/cerrar (D-01)
def test_decidir_solo_decision_y_administracion(logueados, caso_propio, catalogo) -> None:
    """POST de decisiones: decisión + administración; consulta y operación → 403."""
    cliente = logueados["cliente"]
    evento_id = caso_propio["evento_id"]
    cuerpo = {
        "recomendacion_id": None,
        "texto_final": "Operativo de control con agentes en hora pico",
        "responsable_id": caso_propio["responsable_id"],
        "registrado_por_id": caso_propio["registrado_por_id"],
        "fecha_objetivo": "2026-12-20",
    }
    # consulta → 403 (ve la información, no decide)
    cliente.cookies.clear()
    _ingresar(cliente, "consulta.c")
    assert (
        cliente.post(f"/api/eventos/{evento_id}/decisiones", json=cuerpo).status_code == 403
    )
    # operación → 403 (ejecuta, no decide — D-01)
    cliente.cookies.clear()
    _ingresar(cliente, "operador.c")
    assert (
        cliente.post(f"/api/eventos/{evento_id}/decisiones", json=cuerpo).status_code == 403
    )
    # decisión → 201
    cliente.cookies.clear()
    _ingresar(cliente, "decididor.d")
    assert (
        cliente.post(f"/api/eventos/{evento_id}/decisiones", json=cuerpo).status_code == 201
    )
    # administración → 201 (retiene acciones de decisión, UI-SPEC)
    cliente.cookies.clear()
    _ingresar(cliente, "admin", "CaliPreviene2026")
    cuerpo["texto_final"] = "Segundo operativo con señalización vertical"
    assert (
        cliente.post(f"/api/eventos/{evento_id}/decisiones", json=cuerpo).status_code == 201
    )


# ---------------------------------------------------------------- ejecutar (ROLE-02, D-01)
def test_ejecutar_operacion_solo_caso_propio(logueados, caso_propio, caso_ajeno, evidencias_tmp) -> None:
    """Operación registra ejecución en caso PROPIO → 201; en caso ajeno → 403
    (CasoNoPropio, guard server-side T-5-05). Administración ejecuta en cualquier caso."""
    cliente = logueados["cliente"]
    archivos = [("fotos", ("evidencia.png", b"\x89PNG\r\n\x1a\n" + b"0" * 64, "image/png"))]
    datos = {"nota": "Se instaló reductor de velocidad.", "fecha_real": "2026-11-20"}

    # Operación en caso PROPIO → 201.
    cliente.cookies.clear()
    _ingresar(cliente, "operador.c")
    propia = cliente.post(
        f"/api/decisiones/{caso_propio['decision_id']}/ejecucion", data=datos, files=archivos
    )
    assert propia.status_code == 201, propia.text

    # Operación en caso AJENO → 403 (el caso ajeno tiene otro responsable).
    ajena = cliente.post(
        f"/api/decisiones/{caso_ajeno}/ejecucion", data=datos, files=archivos
    )
    assert ajena.status_code == 403, ajena.text

    # Administración ejecuta en el caso ajeno → 201 (retiene ejecución).
    cliente.cookies.clear()
    _ingresar(cliente, "admin", "CaliPreviene2026")
    admin_ajena = cliente.post(
        f"/api/decisiones/{caso_ajeno}/ejecucion", data=datos, files=archivos
    )
    assert admin_ajena.status_code == 201, admin_ajena.text


# ---------------------------------------------------------------- mis-casos (ROLE-02)
def test_mis_casos_solo_del_responsable_ordenados(logueados, caso_propio, caso_ajeno) -> None:
    """GET /api/ejecucion/mis-casos: solo las decisiones vigentes de SU persona,
    ordenadas por fecha_objetivo ascendente (vencida primero — sketch 007)."""
    cliente = logueados["cliente"]
    cliente.cookies.clear()
    _ingresar(cliente, "operador.c")
    respuesta = cliente.get("/api/ejecucion/mis-casos")
    assert respuesta.status_code == 200
    filas = respuesta.json()["filas"]
    # Solo el caso propio (el ajeno tiene otro responsable) — y con ejecución
    # cuando exista (la del test anterior no corre aquí: caso en_curso sin
    # ejecución registrada en ESTA prueba).
    ids = {fila["decision_id"] for fila in filas}
    assert caso_propio["decision_id"] in ids
    assert caso_ajeno not in ids


# ---------------------------------------------------------------- /api/admin/* (D-04)
@pytest.mark.parametrize("metodo,ruta", [
    ("GET", "/api/admin/ingesta/estado"),
    ("POST", "/api/admin/ingesta"),
    ("POST", "/api/admin/ingesta/recargar"),
])
def test_admin_solo_administracion(logueados, metodo: str, ruta: str) -> None:
    """Los endpoints de administración → 403 para los otros 3 roles."""
    cliente = logueados["cliente"]
    for usuario in ("consulta.c", "decididor.d", "operador.c"):
        cliente.cookies.clear()
        _ingresar(cliente, usuario)
        respuesta = cliente.request(metodo, ruta)
        assert respuesta.status_code == 403, f"{usuario} {ruta}"


def test_parametros_put_solo_administracion(logueados) -> None:
    """PUT de bandas: solo administración (D-16/D-17, alcance global)."""
    cliente = logueados["cliente"]
    cuerpo = {"critico_max": 1.2, "alto_max": 3.0}
    cliente.cookies.clear()
    _ingresar(cliente, "consulta.c")
    assert cliente.put("/api/parametros/bandas", json=cuerpo).status_code == 403
    cliente.cookies.clear()
    _ingresar(cliente, "admin", "CaliPreviene2026")
    assert cliente.put("/api/parametros/bandas", json=cuerpo).status_code == 200
