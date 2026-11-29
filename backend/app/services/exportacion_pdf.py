"""Generación de PDFs de exportación (Fase 5, EXPORT-01/03; D-15/D-11).

reportlab platypus sobre BytesIO (RESEARCH Pattern 5): estilo sobrio
institucional con Helvetica/WinAnsi — cubre á é í ó ú ñ (A3).

- Marca "DATOS SIMULADOS · PILOTO" en el encabezado de TODOS los documentos
  mientras la fuente sea simulada (D-15 — honestidad institucional también
  fuera de la aplicación).
- Nota al pie "Datos protegidos por Ley 1581 de 2012 — uso institucional."
  SOLO en los documentos con datos de personas (ficha del caso — D-11); el
  comparativo es agregado por intersección y no la lleva.
- El PET va con coma decimal en el TEXTO del PDF (presentación es-CO); el
  Excel crudo lo lleva como número crudo (D-14, Pitfall 7).
"""
from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# Colores del tema (mismos del frontend — sobriedad institucional).
TINTA = colors.HexColor("#0F2340")
TEAL = colors.HexColor("#146356")
GRIS = colors.HexColor("#445069")
BORDE = colors.HexColor("#DFE5EE")

MARCA_SIMULADOS = "DATOS SIMULADOS · PILOTO"
NOTA_LEY = "Datos protegidos por Ley 1581 de 2012 — uso institucional."

_estilos = getSampleStyleSheet()
_estilo_marca = ParagraphStyle(
    "marca", parent=_estilos["Normal"], fontName="Helvetica-Bold", fontSize=9,
    textColor=colors.HexColor("#9A7B0A"), spaceAfter=2 * mm,
)
_estilo_titulo = ParagraphStyle(
    "titulo", parent=_estilos["Title"], fontName="Helvetica-Bold", fontSize=16,
    textColor=TINTA, spaceAfter=1 * mm,
)
_estilo_subtitulo = ParagraphStyle(
    "subtitulo", parent=_estilos["Normal"], fontName="Helvetica", fontSize=10,
    textColor=GRIS, spaceAfter=4 * mm,
)
_estilo_seccion = ParagraphStyle(
    "seccion", parent=_estilos["Heading2"], fontName="Helvetica-Bold", fontSize=12,
    textColor=TINTA, spaceBefore=4 * mm, spaceAfter=2 * mm,
)
_estilo_nota = ParagraphStyle(
    "nota", parent=_estilos["Normal"], fontName="Helvetica-Oblique", fontSize=8,
    textColor=GRIS, spaceBefore=6 * mm,
)


def _tabla_clave_valor(filas: list[tuple[str, str]]) -> Table:
    """Tabla clave/valor sobria: etiqueta en negrilla, valor normal.

    Los valores None se muestran como "—" (Paragraph(None) revienta)."""
    datos = [
        [
            Paragraph(f"<b>{clave}</b>", _estilos["Normal"]),
            Paragraph(valor if valor else "—", _estilos["Normal"]),
        ]
        for clave, valor in filas
    ]
    tabla = Table(datos, colWidths=[55 * mm, 110 * mm])
    tabla.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, BORDE),
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#FAFBFD")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return tabla


def _documento(titulo: str, subtitulo: str) -> tuple[io.BytesIO, SimpleDocTemplate, list]:
    """Documento base con marca de simulados + título + subtítulo.

    pageCompression=0: el texto queda sin comprimir en el PDF — los tests
    pueden afirmar el contenido con una búsqueda latin-1 (y el visor no
    cambia: es un ajuste de compresión, no de contenido)."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter, topMargin=18 * mm, bottomMargin=18 * mm, pageCompression=0
    )
    flujo: list = [
        Paragraph(MARCA_SIMULADOS, _estilo_marca),
        Paragraph(titulo, _estilo_titulo),
        Paragraph(subtitulo, _estilo_subtitulo),
        Spacer(1, 2 * mm),
    ]
    return buffer, doc, flujo


def _cerrar(buffer: io.BytesIO, doc: SimpleDocTemplate, flujo: list) -> bytes:
    doc.build(flujo)
    buffer.seek(0)
    return buffer.read()


def _pet_texto(pet: float | None) -> str:
    """PET con coma decimal en el TEXTO del PDF (presentación es-CO)."""
    if pet is None:
        return "—"
    return f"{pet:.2f}".replace(".", ",") + " s"


def ficha_pdf(datos: dict) -> bytes:
    """Ficha PDF del caso (EXPORT-01): evento + prioridad explicada +
    recomendación + decisión + ejecución. LLEVA nota Ley 1581 (datos de
    personas: responsable y ejecutor)."""
    buffer, doc, flujo = _documento(
        "Ficha del caso",
        f"EV-{datos['evento_id']} · {datos['interseccion_nombre']}",
    )

    flujo.append(Paragraph("El evento", _estilo_seccion))
    flujo.append(
        _tabla_clave_valor(
            [
                ("Intersección", datos["interseccion_nombre"]),
                ("Fecha y hora", datos["fecha_hora"]),
                ("PET", _pet_texto(datos.get("pet_segundos"))),
                ("Actor principal", datos.get("actor_principal", "—")),
                ("Actor secundario", datos.get("actor_secundario", "—")),
            ]
        )
    )
    flujo.append(Spacer(1, 2 * mm))

    flujo.append(Paragraph("Prioridad explicada", _estilo_seccion))
    flujo.append(
        _tabla_clave_valor(
            [
                ("Fuente", datos.get("fuente", "—")),
                ("Periodo", datos.get("periodo", "—")),
                ("Criterio aplicado", datos.get("criterio", "—")),
                ("Nivel de confianza", datos.get("nivel_confianza", "—")),
                ("Limitaciones", datos.get("limitaciones", "—")),
            ]
        )
    )
    flujo.append(Spacer(1, 2 * mm))

    flujo.append(Paragraph("Recomendación y decisión", _estilo_seccion))
    flujo.append(
        _tabla_clave_valor(
            [
                ("Recomendación", datos.get("recomendacion", "—")),
                ("Decisión", datos.get("decision", "—")),
                ("Quién decidió", datos.get("quien_decidio", "—")),
                ("Cuándo", datos.get("cuando_decision", "—")),
                ("Estado", datos.get("estado", "—")),
            ]
        )
    )
    flujo.append(Spacer(1, 2 * mm))

    flujo.append(Paragraph("Ejecución", _estilo_seccion))
    flujo.append(
        _tabla_clave_valor(
            [
                ("Nota de ejecución", datos.get("ejecucion_nota", "—")),
                ("Fecha real", datos.get("ejecucion_fecha", "—")),
                ("Ejecutó", datos.get("ejecucion_responsable", "—")),
                ("Próxima revisión", datos.get("proxima_revision", "—")),
            ]
        )
    )
    flujo.append(Paragraph(NOTA_LEY, _estilo_nota))
    return _cerrar(buffer, doc, flujo)


def comparativo_pdf(datos: dict) -> bytes:
    """Comparativo antes/después (EXPORT-03): duelo titular del PET mínimo +
    conteos por banda. SIN nota de personas (agregado por intersección)."""
    subtitulo = datos.get("interseccion_nombre", "Todas las intersecciones intervenidas")
    buffer, doc, flujo = _documento("Comparativo antes / después", subtitulo)

    pet_antes = datos.get("pet_minimo_antes")
    pet_despues = datos.get("pet_minimo_despues")
    flujo.append(Paragraph("PET mínimo — duelo titular", _estilo_seccion))
    flujo.append(
        _tabla_clave_valor(
            [
                ("Antes (4 semanas)", _pet_texto(pet_antes)),
                ("Después (4 semanas)", _pet_texto(pet_despues)),
            ]
        )
    )
    flujo.append(Spacer(1, 2 * mm))

    conteos_antes = datos.get("conteos_antes", {})
    conteos_despues = datos.get("conteos_despues", {})
    flujo.append(Paragraph("Eventos críticos por banda de severidad", _estilo_seccion))
    filas = [["Banda", "Antes", "Después"]]
    for banda, etiqueta in (("critico", "Crítico"), ("alto", "Alto"), ("moderado", "Moderado")):
        filas.append(
            [
                etiqueta,
                str(conteos_antes.get(banda, "—")),
                str(conteos_despues.get(banda, "—")),
            ]
        )
    tabla = Table(filas, colWidths=[55 * mm, 55 * mm, 55 * mm])
    tabla.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, BORDE),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FAFBFD")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("TEXTCOLOR", (0, 0), (-1, 0), TINTA),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    flujo.append(tabla)
    if datos.get("ventana_completa") is False:
        dias = datos.get("dias_restantes")
        flujo.append(
            Paragraph(
                f"Ventana «después» incompleta: faltan {dias} días para las 4 semanas."
                if dias is not None
                else "Ventana «después» incompleta.",
                _estilo_subtitulo,
            )
        )
    return _cerrar(buffer, doc, flujo)
