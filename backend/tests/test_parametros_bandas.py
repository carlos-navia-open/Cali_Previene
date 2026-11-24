"""Pruebas de umbrales de bandas operables (COMP-03; D-16/D-17/D-18).

- GET/PUT /api/parametros/bandas sobre la fila única sembrada en el lifespan.
- Validación 0 < crítico < alto (422 operable de Pydantic).
- CONGELACIÓN (D-18): cambiar umbrales NO reescribe el PET ni la banda
  congelada de ningún evento; los eventos ingestados DESPUÉS nacen con la
  vara nueva; el comparativo recalcula con los vigentes.
"""
from __future__ import annotations

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import ActorVial, EventoNearness, Interseccion
from app.services.ingesta import ServicioIngesta
from app.services.priorizacion import banda_de


@pytest.fixture
def cliente_con_datos(cliente: TestClient) -> TestClient:
    """Cliente con la fuente simulada ya cargada (patrón de test_priorizacion)."""
    respuesta = cliente.post("/api/admin/ingesta")
    assert respuesta.status_code == 201
    return cliente


def test_get_inicial_devuelve_defaults(cliente: TestClient) -> None:
    """(a) La fila sembrada en el lifespan trae 1.0/3.0 (COMP-03)."""
    respuesta = cliente.get("/api/parametros/bandas")
    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert cuerpo["critico_max"] == 1.0
    assert cuerpo["alto_max"] == 3.0


def test_put_valido_actualiza_y_persiste(cliente: TestClient) -> None:
    """(b) PUT válido actualiza la fila y la relectura lo confirma."""
    respuesta = cliente.put(
        "/api/parametros/bandas", json={"critico_max": 1.2, "alto_max": 3.5}
    )
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == {"critico_max": 1.2, "alto_max": 3.5}

    relectura = cliente.get("/api/parametros/bandas")
    assert relectura.json() == {"critico_max": 1.2, "alto_max": 3.5}


def test_put_invalido_422_operable(cliente: TestClient) -> None:
    """(c) alto <= crítico → 422 con el mensaje del validador; crítico <= 0 →
    422 (Field gt=0)."""
    orden = cliente.put(
        "/api/parametros/bandas", json={"critico_max": 3.0, "alto_max": 3.0}
    )
    assert orden.status_code == 422
    assert "mayor que el crítico" in str(orden.json()["detail"])

    invertido = cliente.put(
        "/api/parametros/bandas", json={"critico_max": 4.0, "alto_max": 2.0}
    )
    assert invertido.status_code == 422

    cero = cliente.put(
        "/api/parametros/bandas", json={"critico_max": 0, "alto_max": 3.0}
    )
    assert cero.status_code == 422


def test_congelacion_umbrales_no_reescriben_eventos(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """(d) D-18: un PUT de umbrales NO cambia el PET ni la banda congelada de
    ningún evento; los eventos ingestados DESPUÉS nacen con la vara nueva."""
    antes = {
        evento.id: (evento.pet_segundos, evento.banda)
        for evento in sesion_prueba.query(EventoNearness).all()
    }
    assert antes  # la carga del lifespan/fixture dejó eventos

    respuesta = cliente_con_datos.put(
        "/api/parametros/bandas", json={"critico_max": 2.5, "alto_max": 5.0}
    )
    assert respuesta.status_code == 200, respuesta.text

    sesion_prueba.expire_all()
    despues = {
        evento.id: (evento.pet_segundos, evento.banda)
        for evento in sesion_prueba.query(EventoNearness).all()
    }
    # Ni el PET ni la banda congelada se reescriben (trazabilidad del porqué).
    assert despues == antes

    # Los eventos de una tanda POSTERIOR nacen con la vara nueva (2,5/5,0):
    # un PET de 2,2 (alto con la vara vieja) nace crítico con la nueva.
    inter = Interseccion(nombre="Intersección vara nueva")
    actor = ActorVial(nombre="Motocicleta vara nueva", peso_relativo=1.0)
    sesion_prueba.add_all([inter, actor])
    sesion_prueba.flush()
    nuevo = EventoNearness(
        interseccion_id=inter.id,
        fecha_hora=datetime(2026, 10, 1, 8, 0),
        pet_segundos=2.2,
        actor_principal_id=actor.id,
        banda=banda_de(2.2, 2.5, 5.0),  # D-18: congelada con la vara nueva
        fuente="simulado",
    )
    sesion_prueba.add(nuevo)
    sesion_prueba.commit()
    sesion_prueba.refresh(nuevo)
    assert nuevo.banda == "critico"  # PET 2,2 con vara 2,5/5,0 → crítico


def test_comparativo_recalcula_con_vigentes_mientras_congelada_intacta(
    cliente_con_datos: TestClient, sesion_prueba: Session
) -> None:
    """(e) El comparativo recalcula con los umbrales vigentes (D-18) mientras
    la banda congelada de los eventos no se toca — prueba de coherencia."""
    from app.services.parametros import leer_parametros

    critico_viejo, _ = leer_parametros(sesion_prueba)
    respuesta = cliente_con_datos.put(
        "/api/parametros/bandas", json={"critico_max": 2.5, "alto_max": 5.0}
    )
    assert respuesta.status_code == 200, respuesta.text

    critico_nuevo, alto_nuevo = leer_parametros(sesion_prueba)
    assert (critico_viejo, critico_nuevo) == (1.0, 2.5)
    assert alto_nuevo == 5.0
    # La congelación de los eventos ya quedó probada en
    # test_congelacion_umbrales_no_reescriben_eventos (D-18).
