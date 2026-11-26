# -*- coding: utf-8 -*-
"""Genera el documento Word del plan de ajustes del 26-nov-2026.

Uso:  python scripts/generar_word_ajustes.py
Entrada:  docs/ajustes-comparacion-plataforma-real-2026-11-26.md
Salida:   docs/ajustes-comparacion-plataforma-real-2026-11-26.docx

Mismo estilo y conversor MD→docx que generar_word.py (PMV): reutiliza sus
funciones auxiliares y adapta el bucle a este documento (sin imágenes incrustadas).
Regenerable: editar el MD y volver a ejecutar.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

from generar_word import (
    GRIS,
    agregar_runs,
    construir_tabla,
    dividir_fila,
    es_fila_tabla,
    es_separador_tabla,
    linea_horizontal,
    sombrear,
)

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "docs" / "ajustes-comparacion-plataforma-real-2026-11-26.md"
DOCX = RAIZ / "docs" / "ajustes-comparacion-plataforma-real-2026-11-26.docx"

AZUL = RGBColor(0x0F, 0x23, 0x40)  # tinta institucional del proyecto


def pie_de_pagina(doc: Document) -> None:
    pie = doc.sections[0].footer
    par = pie.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run("Cali Previene — Plan de ajustes 26-nov-2026 · página ")
    run.font.size = Pt(8)
    run.font.color.rgb = GRIS
    run = par.add_run()
    run.font.size = Pt(8)
    run.font.color.rgb = GRIS
    inicio = OxmlElement("w:fldChar")
    inicio.set(qn("w:fldCharType"), "begin")
    instruccion = OxmlElement("w:instrText")
    instruccion.set(qn("xml:space"), "preserve")
    instruccion.text = "PAGE"
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    run._r.append(inicio)
    run._r.append(instruccion)
    run._r.append(fin)


def main() -> None:
    lineas = MD.read_text(encoding="utf-8").splitlines()
    doc = Document()

    core = doc.core_properties
    core.title = "Cali Previene — Plan de ajustes tras la comparación con la plataforma real (2026-11-26)"
    core.author = "Melissa Ceballos Tenorio"
    core.subject = "Trabajo de Grado — Maestría en Estrategia Digital de Negocios, Universidad ICESI"

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    for nombre, tam in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
        estilo = doc.styles[nombre]
        estilo.font.name = "Calibri"
        estilo.font.size = Pt(tam)
        estilo.font.color.rgb = AZUL
        estilo.font.bold = True

    pie_de_pagina(doc)

    i = 0
    while i < len(lineas):
        linea = lineas[i]

        # Encabezados
        m = re.match(r"^(#{1,3})\s+(.*)$", linea)
        if m:
            nivel = len(m.group(1))
            texto = m.group(2).strip()
            if nivel == 1:
                par = doc.add_paragraph()
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = par.add_run(texto)
                run.bold = True
                run.font.size = Pt(19)
                run.font.color.rgb = AZUL
            else:
                doc.add_heading(texto, level=nivel - 1)
            i += 1
            continue

        # Separador horizontal
        if linea.strip() == "---":
            linea_horizontal(doc)
            i += 1
            continue

        # Tabla
        if es_fila_tabla(linea):
            filas: list[list[str]] = []
            while i < len(lineas) and es_fila_tabla(lineas[i]):
                if not es_separador_tabla(lineas[i]):
                    filas.append(dividir_fila(lineas[i]))
                i += 1
            if filas:
                construir_tabla(doc, filas)
            continue

        # Lista con viñetas
        if re.match(r"^- ", linea):
            while i < len(lineas) and (re.match(r"^- ", lineas[i]) or (lineas[i].startswith("  ") and lineas[i].strip())):
                if re.match(r"^- ", lineas[i]):
                    par = doc.add_paragraph(style="List Bullet")
                    agregar_runs(par, lineas[i][2:].strip())
                else:
                    agregar_runs(par, " " + lineas[i].strip())
                i += 1
            continue

        # Lista numerada
        if re.match(r"^\d+\.\s", linea):
            while i < len(lineas) and (re.match(r"^\d+\.\s", lineas[i]) or (lineas[i].startswith("   ") and lineas[i].strip())):
                if re.match(r"^\d+\.\s", lineas[i]):
                    par = doc.add_paragraph(style="List Number")
                    agregar_runs(par, re.sub(r"^\d+\.\s+", "", lineas[i]).strip())
                else:
                    agregar_runs(par, " " + lineas[i].strip())
                i += 1
            continue

        # Párrafo normal (fusiona líneas envueltas)
        if linea.strip():
            parrafo = [linea.strip()]
            i += 1
            while (
                i < len(lineas)
                and lineas[i].strip()
                and not lineas[i].startswith(("#", ">", "|", "- ", "```"))
                and not re.match(r"^\d+\.\s", lineas[i])
                and lineas[i].strip() != "---"
            ):
                parrafo.append(lineas[i].strip())
                i += 1
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            agregar_runs(par, " ".join(parrafo))
            continue

        i += 1

    doc.save(DOCX)
    print(f"OK → {DOCX}")


if __name__ == "__main__":
    main()
