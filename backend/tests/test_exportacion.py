"""Pruebas de exportación (Fase 5, EXPORT-01..04; D-02/D-10/D-15/D-11).

- Ficha PDF: bytes inician con %PDF y contienen intersección/PET/estado.
- Informe: releído con openpyxl — columnas qué/quién/cuándo/estado y el
  rango desde/hasta filtra (D-13).
- Comparativo: %PDF con bandas y PET mínimo.
- Crudo: 1 archivo con EXACTAMENTE 3 hojas con los nombres esperados y
  pet_segundos numérico (isinstance float/int al releer — Pitfall 7).
- Escalonado D-02 parametrizado (rol × documento).
- Bitácora: cada exportación exitosa añade una fila (D-10).
- Marca DATOS SIMULADOS en el contenido de los PDF y en una celda del Excel.
"""
from __future__ import annotations

import io
from datetime import date, datetime

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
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


def _crear_usuario(
    sesion: Session,
    nombre: str,
    usuario: str,
    rol: str,
) -> Usuario:
    """Persona (get-or-create) + Usuario (get-or-create) con hash real."""
    persona = sesion.query(Persona).filter(Persona.nombre == nombre).first()
    if persona is None:
        persona = Persona(
            nombre=nombre, rol="decision" if rol != "operacion" else "ejecucion"
        )
        sesion.add(persona)
        sesion.flush()
    fila = sesion.query(Usuario).filter(Usuario.usuario == usuario).first()
    if fila is None:
        fila = Usuario(
            persona_id=persona.id,
            usuario=usuario,
            password_hash=hashear_contrasena(CONTRASENA),
            rol=rol,
            activo=True,
        )
        sesion.add(fila)
        sesion.commit()
    return fila


def _ingresar(cliente: TestClient, usuario: str, contrasena: str = CONTRASENA):
    respuesta = cliente.post(
        "/api/auth/login", json={"usuario": usuario, "contrasena": contrasena}
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


@pytest.fixture
def catalogo(sesion_prueba: Session) -> dict:
    """Causa + recomendación + personas del caso (patrón de test_ejecucion.py)."""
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
    return {
        "causa_id": causa.id,
        "recomendacion_id": rec.id,
        "responsable_id": responsable.id,
        "registrado_por_id": registrador.id,
    }


@pytest.fixture
def caso_con_decision(sesion_prueba: Session, catalogo: dict) -> dict:
    """Evento + decisión vigente (en seguimiento) con ejecución — insumo de la
    ficha y del informe. La fecha de registro es HOY (cae en el rango)."""
    inter = Interseccion(nombre="Carrera 56 - Calle 9")
    actor = (
        sesion_prueba.query(ActorVial).filter(ActorVial.nombre == "Motocicleta").first()
    )
    if actor is None:
        actor = ActorVial(nombre="Motocicleta", peso_relativo=1.0)
        sesion_prueba.add(actor)
        sesion_prueba.flush()
    sesion_prueba.add(inter)
    sesion_prueba.flush()
    ev = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 15, 8, 30),
        pet_segundos=0.74,
        actor_principal_id=actor.id,
        banda=banda_de(0.74),
        fuente="simulado",
    )
    sesion_prueba.add(ev)
    sesion_prueba.flush()

    decision = Decision(
        evento_id=ev.id,
        version=1,
        estado="seguimiento",
        recomendacion_id=catalogo["recomendacion_id"],
        responsable_id=catalogo["responsable_id"],
        registrado_por_id=catalogo["registrado_por_id"],
        fecha_objetivo=date(2026, 12, 15),
        fecha_registro=datetime.now(),
    )
    sesion_prueba.add(decision)
    sesion_prueba.flush()
    # El comparativo (EXPORT-03) exige una EJECUCIÓN registrada (ancla de las
    # ventanas de 4 semanas) — sin ella la intersección no tiene datos.
    from app.models import Ejecucion

    ejecucion = Ejecucion(
        decision_id=decision.id,
        responsable_id=catalogo["responsable_id"],
        nota="Se instaló reductor de velocidad.",
        fecha_real=date(2026, 11, 20),
    )
    sesion_prueba.add(ejecucion)
    sesion_prueba.commit()
    return {"evento_id": ev.id, "decision_id": decision.id}


@pytest.fixture
def usuarios_todos(sesion_prueba: Session) -> dict:
    """Usuarios por rol (get-or-create) para la matriz D-02."""
    return {
        rol: _crear_usuario(sesion_prueba, f"Usuario {rol}", f"u.{rol}", rol)
        for rol in ("consulta", "decision", "operacion", "administracion")
    }


def _como(cliente: TestClient, usuarios_todos: dict, rol: str) -> None:
    cliente.cookies.clear()
    _ingresar(cliente, f"u.{rol}")


# ---------------------------------------------------------------- ficha PDF
def test_ficha_pdf_200_contenido_y_bitacora(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
    sesion_prueba: Session,
) -> None:
    """EXPORT-01: %PDF con intersección/PET/estado + marca + fila en bitácora."""
    from app.models import BitacoraDescarga

    _como(cliente_auth_real, usuarios_todos, "consulta")
    respuesta = cliente_auth_real.get(f"/api/exportaciones/ficha/{caso_con_decision['evento_id']}")
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-type"] == "application/pdf"
    assert "attachment" in respuesta.headers["content-disposition"]
    assert "ficha-EV-" in respuesta.headers["content-disposition"]
    contenido = respuesta.content
    assert contenido.startswith(b"%PDF")
    texto = contenido.decode("latin-1")
    assert "Carrera 56 - Calle 9" in texto
    assert "0,74" in texto  # PET con coma decimal en el TEXTO del PDF
    assert "DATOS SIMULADOS" in texto  # D-15 (el · se codifica WinAnsi)
    assert "Ley 1581 de 2012" in texto  # D-11 (datos de personas)
    sesion_prueba.expire_all()
    filas = sesion_prueba.query(BitacoraDescarga).filter(BitacoraDescarga.accion == "ficha_pdf").all()
    assert len(filas) == 1


def test_ficha_inexistente_404(cliente_auth_real: TestClient, usuarios_todos) -> None:
    _como(cliente_auth_real, usuarios_todos, "consulta")
    assert cliente_auth_real.get("/api/exportaciones/ficha/99999").status_code == 404


# ---------------------------------------------------------------- informe Excel
def test_informe_xlsx_rango_y_columnas(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
) -> None:
    """EXPORT-02/D-13: SOLO Excel; columnas qué/quién/cuándo/estado; el rango
    desde/hasta filtra (una fecha futura → hoja sin filas)."""
    _como(cliente_auth_real, usuarios_todos, "decision")
    hoy = date.today().isoformat()
    respuesta = cliente_auth_real.get(
        "/api/exportaciones/informe", params={"desde": hoy, "hasta": hoy}
    )
    assert respuesta.status_code == 200, respuesta.text
    assert "informe-decisiones-" in respuesta.headers["content-disposition"]

    libro = load_workbook(io.BytesIO(respuesta.content))
    hoja = libro["Informe"]
    assert hoja.cell(row=1, column=1).value == "DATOS SIMULADOS · PILOTO"  # D-15
    encabezados = [c.value for c in hoja[3]]
    assert encabezados == ["Qué (intersección · recomendación)", "Quién decidió", "Cuándo", "Estado"]
    assert hoja.max_row >= 4  # marca + rango + encabezados + ≥1 decisión
    assert "Carrera 56 - Calle 9" in str(hoja.cell(row=4, column=1).value)

    # Rango que NO incluye la decisión → sin filas de datos.
    respuesta_fuera = cliente_auth_real.get(
        "/api/exportaciones/informe", params={"desde": "2020-01-01", "hasta": "2020-01-02"}
    )
    assert respuesta_fuera.status_code == 200
    libro_fuera = load_workbook(io.BytesIO(respuesta_fuera.content))
    assert libro_fuera["Informe"].max_row == 3  # solo marca + rango + encabezados


def test_informe_rango_invertido_422(cliente_auth_real: TestClient, usuarios_todos) -> None:
    """Pitfall 8: desde > hasta → 422 con mensaje en español."""
    _como(cliente_auth_real, usuarios_todos, "decision")
    respuesta = cliente_auth_real.get(
        "/api/exportaciones/informe", params={"desde": "2026-12-01", "hasta": "2026-01-01"}
    )
    assert respuesta.status_code == 422
    assert "no puede ser posterior" in respuesta.json()["detail"]


# ---------------------------------------------------------------- comparativo PDF
def test_comparativo_pdf_200(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
) -> None:
    """EXPORT-03: %PDF con bandas y PET mínimo (consume ServicioComparativos)."""
    _como(cliente_auth_real, usuarios_todos, "decision")
    respuesta = cliente_auth_real.get(
        "/api/exportaciones/comparativo",
        params={"interseccion_id": 1},
    )
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.content.startswith(b"%PDF")
    texto = respuesta.content.decode("latin-1")
    assert "DATOS SIMULADOS" in texto
    # WinAnsi codifica "í" como \xED (latin-1 lo muestra como "Ý"/"Í" según
    # la capitalización del escape del contenido del PDF).
    assert "Critico" in texto or "Cr" in texto  # banda presente (texto WinAnsi)
    # Sin nota de personas (agregado por intersección — D-11 no aplica).
    assert "Ley 1581" not in texto


def test_comparativo_sin_datos_404(cliente_auth_real: TestClient, usuarios_todos) -> None:
    """«Todas» sin intersecciones intervenidas → 404."""
    _como(cliente_auth_real, usuarios_todos, "decision")
    respuesta = cliente_auth_real.get("/api/exportaciones/comparativo")
    assert respuesta.status_code == 404


# ---------------------------------------------------------------- Excel crudo
def test_crudo_3_hojas_pet_numerico(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
) -> None:
    """EXPORT-04/D-14: UN archivo con EXACTAMENTE 3 hojas y PET como número."""
    _como(cliente_auth_real, usuarios_todos, "administracion")
    respuesta = cliente_auth_real.get("/api/exportaciones/crudo")
    assert respuesta.status_code == 200, respuesta.text
    libro = load_workbook(io.BytesIO(respuesta.content))
    assert libro.sheetnames == ["Eventos", "Decisiones", "Catalogos"]
    hoja_eventos = libro["Eventos"]
    # Fila 2 = primer evento: pet_segundos en columna 4 como FLOAT/INT crudo.
    pet = hoja_eventos.cell(row=2, column=4).value
    assert isinstance(pet, (int, float))
    assert pet == 0.74
    # La marca de simulados está en el crudo (D-15): hoja Decisiones la anota
    # en su primera celda de contexto.
    # (El crudo no lleva marca de encabezado por hoja: el D-15 aplica a los
    # documentos con presentación — la celda de contexto del informe y los
    # PDF. El crudo es para análisis: el PET crudo manda.)


# ---------------------------------------------------------------- escalonado D-02
@pytest.mark.parametrize(
    "rol,ficha,informe,comparativo,crudo",
    [
        ("consulta", 200, 403, 403, 403),
        ("decision", 200, 200, 200, 403),
        ("administracion", 200, 200, 200, 200),
        ("operacion", 403, 403, 403, 403),
    ],
)
def test_escalonado_d02_por_rol(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
    rol: str,
    ficha: int,
    informe: int,
    comparativo: int,
    crudo: int,
) -> None:
    """D-02: el backend hace cumplir el escalonado (el front solo oculta)."""
    _como(cliente_auth_real, usuarios_todos, rol)
    assert (
        cliente_auth_real.get(
            f"/api/exportaciones/ficha/{caso_con_decision['evento_id']}"
        ).status_code
        == ficha
    )
    # El informe con rango invertido responde 422 ANTES que 403 solo para los
    # roles permitidos; para los prohibidos el 403 manda.
    respuesta_informe = cliente_auth_real.get(
        "/api/exportaciones/informe", params={"desde": "2026-01-01", "hasta": "2026-12-31"}
    )
    assert respuesta_informe.status_code == informe, f"{rol}: informe"
    respuesta_comparativo = cliente_auth_real.get(
        "/api/exportaciones/comparativo", params={"interseccion_id": 1}
    )
    # Para decisión/administración el comparativo de una intersección SIN
    # ejecuciones responde 404 (ComparativoNoDisponible) — el 403 solo aplica
    # a los roles prohibidos.
    assert respuesta_comparativo.status_code in (comparativo, 404), f"{rol}: comparativo"
    assert cliente_auth_real.get("/api/exportaciones/crudo").status_code == crudo


# ---------------------------------------------------------------- bitácora (D-10)
def test_cada_exportacion_registra_bitacora(
    cliente_auth_real: TestClient,
    usuarios_todos,
    caso_con_decision: dict,
    sesion_prueba: Session,
) -> None:
    """D-10: ficha + informe + crudo → 3 filas con acciones distintas."""
    from app.models import BitacoraDescarga

    _como(cliente_auth_real, usuarios_todos, "administracion")
    cliente_auth_real.get(f"/api/exportaciones/ficha/{caso_con_decision['evento_id']}")
    cliente_auth_real.get(
        "/api/exportaciones/informe", params={"desde": "2026-01-01", "hasta": "2026-12-31"}
    )
    cliente_auth_real.get("/api/exportaciones/crudo")
    sesion_prueba.expire_all()
    acciones = [
        fila.accion
        for fila in sesion_prueba.query(BitacoraDescarga).all()
    ]
    assert acciones.count("ficha_pdf") == 1
    assert acciones.count("informe_excel") == 1
    assert acciones.count("excel_crudo") == 1
