"""
MODULOS_1/dibujar_tabla_sin_imagen.py
--------------------------------------
Dibuja una tabla de productos sin imagen en una slide.

Cambios respecto a la versión anterior:
  - Estructura de datos MODOS_TABLA elimina triple if/elif
  - _fmt_eur movido a utils/formato.formatear_euro
  - except desnudo corregido
  - Truncado de descripción con '…'
  - _fmt_eur definida dentro de función → ahora a nivel de módulo via utils
  - row_h con unidades explícitas
  - Colores usan utils/constantes
  - Formato visual separado del relleno de datos
"""

import logging

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

from scripts_PyQt6.utils.formato import formatear_euro
from scripts_PyQt6.utils.constantes import (
    COLOR_CABECERA_FONDO, COLOR_CABECERA_TEXTO,
    COLOR_FILA_ALTERNA, COLOR_TEXTO,
    FUENTE_CABECERA_TABLA, FUENTE_DATO_TABLA,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Configuración de modos de tabla
# ---------------------------------------------------------------------------

ROW_HEIGHT_INCHES = Inches(0.32)  # altura de cada fila

MODOS_TABLA = {
    "sin_precio": {
        "headers": ["Descripción", "Unidades"],
        "anchos":  [Inches(5.8), Inches(1.2)],
        "campos":  ["descripcion", "unidades"],
        "max_desc": 85,
    },
    "sin_promo": {
        "headers": ["Descripción", "Uds.", "Precio"],
        "anchos":  [Inches(5.0), Inches(1.0), Inches(1.0)],
        "campos":  ["descripcion", "unidades", "precio"],
        "max_desc": 70,
    },
    "completo": {
        "headers": ["Descripción", "Uds.", "Precio", "Promoción"],
        "anchos":  [Inches(3.8), Inches(0.7), Inches(0.9), Inches(1.6)],
        "campos":  ["descripcion", "unidades", "precio", "promocion_fmt"],
        "max_desc": 55,
    },
}


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def dibujar_tabla_sin_imagen(slide, productos_sin_imagen, top_pos=None, config=None):
    """
    Dibuja una tabla de productos sin imagen adaptando columnas según config.
    Devuelve el objeto tabla o None si no hay productos.
    """
    if not productos_sin_imagen:
        return None

    incluir_precios = config.get("incluir_precios", True) if config else True
    incluir_promos  = config.get("incluir_promos",  True) if config else True

    modo = _seleccionar_modo(incluir_precios, incluir_promos)
    cfg_modo = MODOS_TABLA[modo]

    left   = Inches(0.25)
    top    = top_pos if top_pos is not None else Inches(1.5)
    width  = Inches(7.0)
    rows   = len(productos_sin_imagen) + 1  # +1 para cabecera
    height = ROW_HEIGHT_INCHES * rows
    cols   = len(cfg_modo["headers"])

    shape = slide.shapes.add_table(rows, cols, left, top, width, height)
    table = shape.table
    table.first_row = True

    _ajustar_anchos(table, cfg_modo["anchos"])
    _pintar_cabecera(table, cfg_modo["headers"])
    _rellenar_datos(table, productos_sin_imagen, cfg_modo)
    _aplicar_formato_visual(table, cols)

    return table


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _seleccionar_modo(incluir_precios: bool, incluir_promos: bool) -> str:
    if not incluir_precios:
        return "sin_precio"
    if not incluir_promos:
        return "sin_promo"
    return "completo"


def _ajustar_anchos(table, anchos: list):
    for i, ancho in enumerate(anchos):
        table.columns[i].width = ancho


def _pintar_cabecera(table, headers: list):
    for col, texto in enumerate(headers):
        cell = table.cell(0, col)
        cell.text = texto
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_CABECERA_FONDO

        p = cell.text_frame.paragraphs[0]
        p.font.bold  = True
        p.font.size  = FUENTE_CABECERA_TABLA
        p.font.color.rgb = COLOR_CABECERA_TEXTO


def _rellenar_datos(table, productos: list, cfg_modo: dict):
    campos   = cfg_modo["campos"]
    max_desc = cfg_modo["max_desc"]

    for i, prod in enumerate(productos, start=1):
        for col, campo in enumerate(campos):
            valor = prod.get(campo, "") or ""

            if campo == "descripcion":
                texto = str(valor)
                if len(texto) > max_desc:
                    texto = texto[:max_desc] + "…"
            elif campo in ("precio", "precio_final"):
                texto = formatear_euro(valor)
            elif campo == "promocion_fmt":
                # Combinar promocion + sin_cargo en "5 + 1" o solo "5" si no hay sin_cargo
                promo     = prod.get("promocion")
                sin_cargo = prod.get("sin_cargo")
                if promo and sin_cargo:
                    texto = f"{promo} + {sin_cargo}"
                elif promo:
                    texto = str(promo)
                else:
                    texto = ""
            else:
                texto = str(valor) if valor else ""

            table.cell(i, col).text = texto


def _aplicar_formato_visual(table, cols: int):
    """Aplica tamaño de fuente y color alterno de filas."""
    rows = table.rows
    for i in range(1, len(rows)):
        for col in range(cols):
            cell = table.cell(i, col)

            if i % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = COLOR_FILA_ALTERNA

            p = cell.text_frame.paragraphs[0]
            p.font.size      = FUENTE_DATO_TABLA
            p.font.color.rgb = COLOR_TEXTO