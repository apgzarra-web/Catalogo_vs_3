"""
MODULOS_1/crear_slide_proveedor.py
-----------------------------------
Crea la slide base de cada proveedor (cabecera con logos y título).


  - Usa utils/imagenes.buscar_imagen() en vez de lógica inline duplicada
  - Usa utils/constantes para logos, colores y medidas
  - proveedor_id eliminado del signature (no se usaba)
  - print reemplazado por logging
  - RUTA_LOGOS alias innecesario eliminado
  - Import comentado eliminado
  - Trailing # eliminado
  - Extraído en helpers privados por sección
"""

import logging

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from scripts_PyQt6.utils.imagenes import buscar_imagen
from scripts_PyQt6.utils.constantes import (
    LOGO_ZARRACINA,
    CARPETA_LOGOS_PROVEEDORES_STR,
    COLOR_CORPORATIVO,
    FUENTE_TITULO_PROVEEDOR,
    LOGO_PROVEEDOR_LEFT, LOGO_PROVEEDOR_TOP, LOGO_PROVEEDOR_WIDTH,
    LOGO_ZARRACINA_LEFT, LOGO_ZARRACINA_TOP, LOGO_ZARRACINA_WIDTH,
    TITULO_PROVEEDOR_TOP,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def crear_slide_base_proveedor(prs, proveedor_info):
    """
    Crea una slide en blanco con cabecera del proveedor:
      - Logo del proveedor (arriba izquierda)
      - Logo Zarracina (arriba derecha)
      - Nombre del proveedor (centrado debajo)

    Nota: proveedor_id se eliminó del signature porque no se usaba.
    Si en el futuro se necesita, añadirlo como parámetro opcional.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    W = prs.slide_width

    _añadir_logo_proveedor(slide, proveedor_info)
    _añadir_logo_zarracina(slide, W)
    _añadir_titulo_proveedor(slide, proveedor_info, W)

    return slide


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _añadir_logo_proveedor(slide, proveedor_info):
    nombre_logo = getattr(proveedor_info, "logo", "") or ""
    ruta = buscar_imagen(nombre_logo, CARPETA_LOGOS_PROVEEDORES_STR)

    if ruta:
        slide.shapes.add_picture(
            ruta,
            left=LOGO_PROVEEDOR_LEFT,
            top=LOGO_PROVEEDOR_TOP,
            width=LOGO_PROVEEDOR_WIDTH,
        )
    else:
        logger.warning("Logo no encontrado para proveedor '%s': '%s'",
                       getattr(proveedor_info, "nombre", "?"), nombre_logo)


def _añadir_logo_zarracina(slide, W):
    import os
    if not os.path.exists(LOGO_ZARRACINA):
        logger.warning("Logo Zarracina no encontrado: %s", LOGO_ZARRACINA)
        return

    slide.shapes.add_picture(
        LOGO_ZARRACINA,
        left=LOGO_ZARRACINA_LEFT,
        top=LOGO_ZARRACINA_TOP,
        width=LOGO_ZARRACINA_WIDTH,
    )


def _añadir_titulo_proveedor(slide, proveedor_info, W):
    nombre = getattr(proveedor_info, "nombre", "Proveedor") or "Proveedor"

    title_box = slide.shapes.add_textbox(
        Inches(0.5), TITULO_PROVEEDOR_TOP, Inches(6.0), Inches(0.5)
    )
    p = title_box.text_frame.paragraphs[0]
    p.text = nombre
    p.font.size = FUENTE_TITULO_PROVEEDOR
    p.font.bold = True
    p.font.underline = True
    p.font.color.rgb = COLOR_CORPORATIVO
    p.alignment = PP_ALIGN.CENTER