"""
MODULOS_1/generador_indice.py
------------------------------
Genera el índice de navegación y el botón "volver al índice".


  - Bug shadowing ruta_logo corregido (variable módulo vs parámetro)
  - RUTA_LOGOS alias innecesario eliminado
  - IDs numéricos reemplazados por constantes de utils/constantes
  - Control de desbordamiento en índice con >items por columna
  - Extraído en helpers privados por sección
  - camelCase txBox → snake_case tx_box
  - Colores usan utils/constantes
  - Comentario de ancho A4 incorrecto eliminado
"""

import logging
import os

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from scripts_PyQt6.utils.constantes import (
    LOGO_ZARRACINA,
    COLOR_AZUL_OSCURO, COLOR_CORPORATIVO,
    FUENTE_TITULO_INDICE,
    FUENTE_BOTON_VOLVER,
    SLIDE_WIDTH, SLIDE_HEIGHT,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constantes de layout del índice
# ---------------------------------------------------------------------------

UMBRAL_COMPACTO   = 20    # más de este número → letra pequeña y espaciado reducido
MAX_ITEMS_COLUMNA = 35    # límite por columna para evitar desbordamiento

COL_1_X = Inches(0.4)
COL_2_X = Inches(4.0)
Y_INICIO = Inches(1.1)

ESPACIADO_NORMAL   = Inches(0.28)
ESPACIADO_COMPACTO = Inches(0.18)

FUENTE_ITEM_INDICE_NORMAL   = Pt(11)
FUENTE_ITEM_INDICE_COMPACTO = Pt(8)

ANCHO_COLUMNA = Inches(3.4)

# Botón "volver al índice"
BTN_LEFT   = Inches(5.4)
BTN_TOP    = Inches(9.6)
BTN_WIDTH  = Inches(2.0)
BTN_HEIGHT = Inches(0.4)


# ---------------------------------------------------------------------------
# Función principal: rellenar índice
# ---------------------------------------------------------------------------

def rellenar_indice_en_slide(slide, mapa_navegacion: list, ruta_logo: str = None):
    """
    Rellena una slide vacía con el índice de navegación.

    mapa_navegacion: lista de dicts {"titulo": str, "destino": slide}
    ruta_logo: ruta al logo a mostrar (por defecto LOGO_ZARRACINA)
    """
    logo = ruta_logo or LOGO_ZARRACINA

    _insertar_logo_indice(slide, logo)
    _insertar_titulo_indice(slide)
    _insertar_items_indice(slide, mapa_navegacion)


# ---------------------------------------------------------------------------
# Función auxiliar: botón volver
# ---------------------------------------------------------------------------

def añadir_boton_volver_indice(slide_actual, slide_indice):
    """
    Añade un botón '🏠 ÍNDICE' en la esquina inferior derecha
    que al hacer clic navega al índice.
    """
    tx_box = slide_actual.shapes.add_textbox(BTN_LEFT, BTN_TOP, BTN_WIDTH, BTN_HEIGHT)
    tf = tx_box.text_frame
    tf.word_wrap = False

    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT

    run = p.add_run()
    run.text = "🏠 ÍNDICE"
    run.font.size = FUENTE_BOTON_VOLVER
    run.font.bold = True
    run.font.color.rgb = COLOR_CORPORATIVO

    tx_box.click_action.target_slide = slide_indice


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _insertar_logo_indice(slide, ruta_logo: str):
    if not ruta_logo or not os.path.exists(ruta_logo):
        logger.warning("Logo no encontrado para índice: %s", ruta_logo)
        return
    logo_w = Inches(1.0)
    slide.shapes.add_picture(ruta_logo, Inches(6.3), Inches(0.2), width=logo_w)


def _insertar_titulo_indice(slide):
    tx_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(6), Inches(0.8))
    p = tx_box.text_frame.paragraphs[0]
    p.text = "ÍNDICE DE CONTENIDOS"
    p.font.size = FUENTE_TITULO_INDICE
    p.font.bold = True


def _insertar_items_indice(slide, mapa_navegacion: list):
    total = len(mapa_navegacion)
    if total == 0:
        return

    compacto  = total > UMBRAL_COMPACTO
    espaciado = ESPACIADO_COMPACTO if compacto else ESPACIADO_NORMAL
    fuente    = FUENTE_ITEM_INDICE_COMPACTO if compacto else FUENTE_ITEM_INDICE_NORMAL

    # Punto de corte para segunda columna
    punto_corte = (total // 2) + (total % 2)

    # Control de desbordamiento
    max_por_col = MAX_ITEMS_COLUMNA
    if punto_corte > max_por_col:
        logger.warning(
            "Índice con %d items — puede desbordar la slide (máx recomendado: %d por columna)",
            total, max_por_col
        )

    x_actual = COL_1_X
    y_pos    = Y_INICIO

    for i, item in enumerate(mapa_navegacion):
        nombre = str(item.get("titulo", "PROVEEDOR")).strip()
        if not nombre:
            continue

        # Cambio de columna
        if i == punto_corte:
            x_actual = COL_2_X
            y_pos    = Y_INICIO

        # Control de desbordamiento por columna
        items_en_col = i if i < punto_corte else i - punto_corte
        if items_en_col >= max_por_col:
            logger.warning("Item '%s' omitido — desbordamiento de columna", nombre)
            continue

        tx_box = slide.shapes.add_textbox(x_actual, y_pos, ANCHO_COLUMNA, espaciado)
        tf = tx_box.text_frame
        tf.margin_top    = 0
        tf.margin_bottom = 0

        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT

        run = p.add_run()
        run.text = f"• {nombre}"
        run.font.size = fuente
        run.font.bold = True
        run.font.color.rgb = COLOR_AZUL_OSCURO

        tx_box.click_action.target_slide = item["destino"]
        y_pos += espaciado