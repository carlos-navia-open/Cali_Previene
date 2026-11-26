# -*- coding: utf-8 -*-
"""Genera el documento Word del PMV a partir de docs/PMV-cali-previene-documento.md.

Uso:  python scripts/generar_word.py
Entrada:  docs/PMV-cali-previene-documento.md
Salida:   docs/PMV-cali-previene-documento.docx

- Convierte encabezados, tablas, listas, citas, negrilla/cursiva/código.
- Incrusta docs/arquitectura-cali-previene.png en la sección de arquitectura.
- Regenerable: editar el MD y volver a ejecutar.
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
MD = RAIZ / "docs" / "PMV-cali-previene-documento.md"
PNG = RAIZ / "docs" / "arquitectura-cali-previene.png"
DOCX = RAIZ / "docs" / "PMV-cali-previene-documento.docx"

AZUL = RGBColor(0x0F, 0x23, 0x40)  # tinta institucional del proyecto
GRIS = RGBColor(0x59, 0x59, 0x59)

INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\n]+\*|`[^`\n]+`)")


def agregar_runs(par, texto: str, base_negrita: bool = False) -> None:
    """Agrega runs interpretando **negrita**, *cursiva* y `código`."""
    for token in INLINE.split(texto):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = par.add_run(token[2:-2])
            run.bold = True
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = par.add_run(token[1:-1])
            run.italic = True
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = par.add_run(token[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0x8A, 0x2B, 0x0F)
        else:
            run = par.add_run(token)
            if base_negrita:
                run.bold = True


def sombrear(par, hex_color: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    par.paragraph_format.element.get_or_add_pPr().append(shd)


def linea_horizontal(doc: Document) -> None:
    par = doc.add_paragraph()
    pPr = par.paragraph_format.element.get_or_add_pPr()
    borde = OxmlElement("w:pBdr")
    abajo = OxmlElement("w:bottom")
    abajo.set(qn("w:val"), "single")
    abajo.set(qn("w:sz"), "6")
    abajo.set(qn("w:color"), "BFBFBF")
    borde.append(abajo)
    pPr.append(borde)
    par.paragraph_format.space_after = Pt(6)


def numero_pagina_en_pie(doc: Document) -> None:
    pie = doc.sections[0].footer
    par = pie.paragraphs[0]
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = par.add_run("Cali Previene — Documento del PMV · página ")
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


def construir_tabla(doc: Document, filas: list[list[str]]) -> None:
    tabla = doc.add_table(rows=len(filas), cols=len(filas[0]))
    tabla.style = "Table Grid"
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, fila in enumerate(filas):
        for j, celda in enumerate(fila):
            celda_doc = tabla.cell(i, j)
            par = celda_doc.paragraphs[0]
            agregar_runs(par, celda, base_negrita=(i == 0))
            for run in par.runs:
                run.font.size = Pt(9.5)
                if i == 0:
                    run.font.color.rgb = AZUL
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def es_fila_tabla(linea: str) -> bool:
    return linea.startswith("|") and linea.endswith("|")


def es_separador_tabla(linea: str) -> bool:
    return bool(re.fullmatch(r"\|(\s*:?-{3,}:?\s*\|)+", linea))


def dividir_fila(linea: str) -> list[str]:
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def main() -> None:
    lineas = MD.read_text(encoding="utf-8").splitlines()
    doc = Document()

    # Metadatos y estilo base
    core = doc.core_properties
    core.title = "Cali Previene — Documento del PMV"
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

    numero_pagina_en_pie(doc)

    i = 0
    insertado_png = False
    while i < len(lineas):
        linea = lineas[i]

        # Bloque de código (``` ... ```)
        if linea.startswith("```"):
            i += 1
            bloque: list[str] = []
            while i < len(lineas) and not lineas[i].startswith("```"):
                bloque.append(lineas[i])
                i += 1
            i += 1
            par = doc.add_paragraph()
            sombrear(par, "F2F2F2")
            par.paragraph_format.space_before = Pt(6)
            par.paragraph_format.space_after = Pt(6)
            run = par.add_run("\n".join(bloque))
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            continue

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

        # Cita (bloque >)
        if linea.startswith(">"):
            while i < len(lineas) and lineas[i].startswith(">"):
                contenido = lineas[i].lstrip("> ").rstrip()
                par = doc.add_paragraph()
                par.paragraph_format.left_indent = Cm(0.6)
                par.paragraph_format.space_after = Pt(2)
                agregar_runs(par, contenido)
                for run in par.runs:
                    run.font.size = Pt(9.5)
                    run.font.color.rgb = GRIS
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

        # Lista con viñetas (contiguación con 2+ espacios)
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
            texto = " ".join(parrafo)
            agregar_runs(par, texto)

            # Incrustar el diagrama donde el MD menciona el PNG (sección arquitectura)
            if not insertado_png and "arquitectura-cali-previene.png" in texto and PNG.exists():
                par_img = doc.add_paragraph()
                par_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                par_img.add_run().add_picture(str(PNG), width=Cm(16))
                pie_img = doc.add_paragraph()
                pie_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = pie_img.add_run("Figura 1. Arquitectura de Cali Previene (v2, actualizada contra el código implementado).")
                run.italic = True
                run.font.size = Pt(9)
                run.font.color.rgb = GRIS
                insertado_png = True
            continue

        i += 1

    doc.save(DOCX)
    print(f"OK → {DOCX}")


if __name__ == "__main__":
    main()
