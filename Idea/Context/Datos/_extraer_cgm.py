# -*- coding: utf-8 -*-
"""Extrae datos del Excel de ejemplo CGM a JSON estructurado + CSV tidy.

Fuente: 20260820VyalizeJunAgo 1.xlsx (ejemplo de lo que retornaría la
Plataforma central CGM Cali y analítica de tráfico).

Uso:  python -X utf8 _extraer_cgm.py
Requiere: openpyxl  (pip install openpyxl)

Salidas (misma carpeta):
- datos-cgm-jun-ago-2026.json  : estructura completa (metadatos, pesos,
  glosario, ranking de peligrosidad, métricas por intersección/periodo/actor)
- datos-cgm-jun-ago-2026.csv   : formato largo tidy (una fila por
  intersección × periodo × actor) para ingesta/analysis

Re-ejecutable si llega una versión nueva del Excel: ajustar RUTA y
PERIODOS según los rangos de fecha de la nueva hoja.
"""
import csv
import json
from pathlib import Path

import openpyxl

RUTA = Path(__file__).parent / "20260820VyalizeJunAgo 1.xlsx"
SALIDA_DIR = RUTA.parent

PERIODOS = {
    "11 JUNIO\n-\n10 JULIO": {"etiqueta": "2026-06-11 → 2026-07-10", "inicio": "2026-06-11", "fin": "2026-07-10", "orden": 1},
    "11 JULIO\n-\n10 AGOSTO": {"etiqueta": "2026-07-11 → 2026-08-10", "inicio": "2026-07-11", "fin": "2026-08-10", "orden": 2},
}
ETIQUETA_PROMEDIO = "Consolidado promedio"

# Normalización de nombres de actor (el Excel trae variantes sin tilde)
ACTOR_NORMALIZADO = {
    "automovil": "Automóvil",
    "automóvil": "Automóvil",
    "motocicleta": "Motocicleta",
    "camion": "Camión",
    "camión": "Camión",
    "bicicleta": "Bicicleta",
    "bus": "Bus",
    "van": "Van",
}


def normalizar_actor(nombre):
    if not isinstance(nombre, str):
        return None
    return ACTOR_NORMALIZADO.get(nombre.strip().lower(), nombre.strip())


def num(valor):
    """None-safe: conserva números, convierte strings numéricos, marca faltantes."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return valor
    try:
        return float(str(valor).replace(",", "."))
    except (ValueError, TypeError):
        return None


def extraer():
    wb = openpyxl.load_workbook(RUTA, read_only=True, data_only=True)

    # ---------- 1. Hoja Consolidado: pesos, glosario, ranking ----------
    consolidado = wb["Consolidado"]
    filas = list(consolidado.iter_rows(values_only=True))

    pesos_actores = []
    glosario = []
    ranking_peligrosidad = []
    seccion = None

    for fila in filas:
        c1 = fila[0] if len(fila) > 0 else None
        c2 = fila[1] if len(fila) > 1 else None
        c3 = fila[2] if len(fila) > 2 else None

        if isinstance(c1, str) and c1.strip().lower() == "actor":
            seccion = "pesos"
            continue
        if isinstance(c1, str) and c1.strip().upper() == "TTC":
            seccion = "glosario"
            glosario.append({"termino": c1.strip(), "definicion": c3})
            continue
        if isinstance(c1, str) and c1.strip().upper().startswith("INTERSECCI"):
            seccion = "ranking"
            continue

        if seccion == "pesos" and c1 and c2 is not None:
            pesos_actores.append({
                "actor": normalizar_actor(c1),
                "peso_relativo": num(c2),
                "sustento": c3,
            })
        elif seccion == "glosario" and c1:
            glosario.append({"termino": str(c1).strip(), "definicion": c3})
        elif seccion == "ranking" and c1 and isinstance(c2, (int, float)):
            ranking_peligrosidad.append({
                "interseccion": str(c1).strip(),
                "peligrosidad_jun_jul": num(c2),
                "peligrosidad_jul_ago": num(fila[3] if len(fila) > 3 else None),
                "peligrosidad_promedio": num(fila[4] if len(fila) > 4 else None),
            })

    # ---------- 2. Hojas de intersecciones ----------
    intersecciones = []
    filas_csv = []

    for nombre_hoja in wb.sheetnames:
        if nombre_hoja == "Consolidado":
            continue
        ws = wb[nombre_hoja]
        periodos_hoja = []
        periodo_actual = None

        for fila in ws.iter_rows(values_only=True):
            c1 = fila[0] if len(fila) > 0 else None
            c2 = fila[1] if len(fila) > 1 else None

            # Encabezado de periodo: celda A trae el rango, F trae el total
            if isinstance(c1, str) and c1.strip() in PERIODOS and c2 and "NEAR MISSES" in str(c2).upper():
                meta = PERIODOS[c1.strip()]
                periodo_actual = {"etiqueta": meta["etiqueta"], "fecha_inicio": meta["inicio"],
                                  "fecha_fin": meta["fin"], "orden": meta["orden"],
                                  "total_near_misses": num(fila[5]), "actores": []}
                periodos_hoja.append(periodo_actual)
                continue

            # Bloque promedio
            if isinstance(c1, str) and c1.strip() == ETIQUETA_PROMEDIO:
                periodo_actual = {"etiqueta": "Promedio del periodo (jun–ago 2026)",
                                  "fecha_inicio": "2026-06-11", "fecha_fin": "2026-08-10",
                                  "orden": 3, "total_near_misses": num(fila[5]),
                                  "actores": [], "es_promedio": True}
                periodos_hoja.append(periodo_actual)
                continue

            # Fila de actor: B=actor, C=volumen, D=velocidad, E=TTC, F=peso
            if periodo_actual and c2 and normalizar_actor(c2) and isinstance(fila[2], (int, float)):
                registro = {
                    "actor": normalizar_actor(c2),
                    "volumen": num(fila[2]),
                    "velocidad_kmh": num(fila[3]),
                    "ttc_segundos": num(fila[4]),
                    "peso_relativo": num(fila[5]),
                }
                periodo_actual["actores"].append(registro)

                if not periodo_actual.get("es_promedio"):
                    filas_csv.append({
                        "interseccion": nombre_hoja.strip(),
                        "periodo": periodo_actual["etiqueta"],
                        "fecha_inicio": periodo_actual["fecha_inicio"],
                        "fecha_fin": periodo_actual["fecha_fin"],
                        "actor": registro["actor"],
                        "volumen": registro["volumen"],
                        "velocidad_kmh": registro["velocidad_kmh"],
                        "ttc_segundos": registro["ttc_segundos"],
                        "peso_relativo": registro["peso_relativo"],
                    })

        periodos_hoja.sort(key=lambda p: p["orden"])
        intersecciones.append({"interseccion": nombre_hoja.strip(), "periodos": periodos_hoja})

    return {
        "pesos_actores": pesos_actores,
        "glosario": glosario,
        "ranking": ranking_peligrosidad,
        "intersecciones": intersecciones,
        "filas_csv": filas_csv,
    }


def main():
    datos = extraer()
    from datetime import date

    documento = {
        "_descripcion": "Datos de ejemplo de la Plataforma central CGM Cali y analítica de tráfico (ENRUTA). Extracción del archivo 20260820VyalizeJunAgo 1.xlsx.",
        "_advertencia": "DATOS DE EJEMPLO / SIMULADOS — no presentar como cifras oficiales. Data AGREGADA por intersección × periodo × actor (no eventos individuales con PET por evento).",
        "_extraido": date.today().isoformat(),
        "_archivo_fuente": RUTA.name,
        "periodo_cobertura": "11 de junio al 10 de agosto de 2026 (2 periodos de ~1 mes + promedio)",
        "pesos_severidad_actores": datos["pesos_actores"],
        "glosario_calculo": datos["glosario"],
        "ranking_peligrosidad_intersecciones": datos["ranking"],
        "intersecciones": datos["intersecciones"],
    }

    ruta_json = SALIDA_DIR / "datos-cgm-jun-ago-2026.json"
    ruta_json.write_text(json.dumps(documento, ensure_ascii=False, indent=2), encoding="utf-8")

    ruta_csv = SALIDA_DIR / "datos-cgm-jun-ago-2026.csv"
    with ruta_csv.open("w", newline="", encoding="utf-8-sig") as f:
        escritor = csv.DictWriter(f, fieldnames=[
            "interseccion", "periodo", "fecha_inicio", "fecha_fin", "actor",
            "volumen", "velocidad_kmh", "ttc_segundos", "peso_relativo"])
        escritor.writeheader()
        escritor.writerows(datos["filas_csv"])

    print(f"OK: {ruta_json.name} ({len(datos['intersecciones'])} intersecciones)")
    print(f"OK: {ruta_csv.name} ({len(datos['filas_csv'])} filas)")


if __name__ == "__main__":
    main()
