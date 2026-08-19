"""
MODULOS_1/crear_slide_titulo.py
--------------------------------
Crea la slide de portada para Industrial Zarracina (Grupo El Gaitero).


  - fecha_str y subtitulo ahora se usan (antes se ignoraban)
  - Extraído en helpers privados por sección
  - Colores y tamaños usan utils/constantes
  - Logos usan utils/constantes (elimina IDs numéricos hardcodeados)
  - Importaciones muertas eliminadas (MSO_SHAPE, Presentation)
  - Código comentado eliminado
  - Numeración de comentarios corregida
  - print reemplazado por logging
"""

import logging
import os
from datetime import datetime

from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from scripts_PyQt6.utils.constantes import (
    LOGO_ZARRACINA, LOGO_GRUPO, LOGO_RIOJA,
    COLOR_ORO, COLOR_TITULO, COLOR_AZUL, COLOR_GRIS_DISCRETO,
    FUENTE_TITULO_PORTADA, FUENTE_FUNDACION, FUENTE_SLOGAN_PORTADA, FUENTE_FECHA,
)
#from scripts_PyQt6.config_rutas_APG import RUTA_FOTO_SIDRA, RUTA_FOTO_VINO
from scripts_PyQt6.config_rutas_ZARRA import RUTA_FOTO_SIDRA, RUTA_FOTO_VINO

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def crear_slide_titulo(prs, titulo_principal: str, subtitulo: str, fecha_str: str = ""):
    """
    Crea la portada del catálogo.
    Si fecha_str está vacío, usa la fecha actual formateada en español.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    W = prs.slide_width
    H = prs.slide_height

    _añadir_texto_fundacion(slide, W)
    _añadir_logo_cabecera(slide, W)
    _añadir_franja_fotos(slide, W)
    _añadir_titulo_principal(slide, W, titulo_principal)
    _añadir_subtitulo(slide, W, subtitulo)
    _añadir_slogan(slide, W)
    _añadir_logos_pie(slide, W, H)
    _añadir_fecha(slide, W, H, fecha_str)

    return slide


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _añadir_texto_fundacion(slide, W):
    tx = slide.shapes.add_textbox(0, Inches(0.15), W, Inches(0.4))
    p = tx.text_frame.paragraphs[0]
    p.text = "Productores y Distribuidores desde 1857"
    p.font.size = FUENTE_FUNDACION
    p.font.color.rgb = COLOR_ORO
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER


def _añadir_logo_cabecera(slide, W):
    if not os.path.exists(LOGO_ZARRACINA):
        logger.warning("Logo Zarracina no encontrado: %s", LOGO_ZARRACINA)
        return
    logo_w = Inches(2.3)
    slide.shapes.add_picture(LOGO_ZARRACINA, (W - logo_w) / 2, Inches(0.55), width=logo_w)


def _añadir_franja_fotos(slide, W):
    alto_foto = Inches(2.2)
    pos_y     = Inches(2.4)

    if os.path.exists(RUTA_FOTO_SIDRA):
        slide.shapes.add_picture(RUTA_FOTO_SIDRA, 0, pos_y, width=W / 2, height=alto_foto)
    else:
        logger.warning("Foto Sidra no encontrada: %s", RUTA_FOTO_SIDRA)

    if os.path.exists(RUTA_FOTO_VINO):
        slide.shapes.add_picture(RUTA_FOTO_VINO, W / 2, pos_y, width=W / 2, height=alto_foto)
    else:
        logger.warning("Foto Vino no encontrada: %s", RUTA_FOTO_VINO)


def _añadir_titulo_principal(slide, W, titulo: str):
    tx = slide.shapes.add_textbox(0, Inches(4.8), W, Inches(1.0))
    p = tx.text_frame.paragraphs[0]
    p.text = titulo
    p.font.size = FUENTE_TITULO_PORTADA
    p.font.bold = True
    p.font.color.rgb = COLOR_TITULO
    p.alignment = PP_ALIGN.CENTER


def _añadir_subtitulo(slide, W, subtitulo: str):
    if not subtitulo:
        return
    tx = slide.shapes.add_textbox(0, Inches(5.9), W, Inches(0.5))
    p = tx.text_frame.paragraphs[0]
    p.text = subtitulo
    p.font.size = Pt(16)
    p.font.color.rgb = COLOR_TITULO
    p.alignment = PP_ALIGN.CENTER


def _añadir_slogan(slide, W):
    tx = slide.shapes.add_textbox(0, Inches(8.79), W - Inches(0.6), Inches(0.8))
    p = tx.text_frame.paragraphs[0]
    p.text = "El Rioja con alma asturiana"
    p.font.size = FUENTE_SLOGAN_PORTADA
    p.font.italic = True
    p.font.bold = True
    p.font.color.rgb = COLOR_AZUL
    p.alignment = PP_ALIGN.RIGHT


def _añadir_logos_pie(slide, W, H):
    if os.path.exists(LOGO_GRUPO):
        slide.shapes.add_picture(LOGO_GRUPO, Inches(0.8), H - Inches(2.0), height=Inches(0.8))
    else:
        logger.warning("Logo Grupo no encontrado: %s", LOGO_GRUPO)

    if os.path.exists(LOGO_RIOJA):
        slide.shapes.add_picture(LOGO_RIOJA, W - Inches(2.5), H - Inches(2.0), height=Inches(0.7))
    else:
        logger.warning("Logo Rioja no encontrado: %s", LOGO_RIOJA)


def _añadir_fecha(slide, W, H, fecha_str: str):
    if not fecha_str:
        meses = [
            "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"
        ]
        ahora = datetime.now()
        fecha_str = f"{meses[ahora.month - 1]} {ahora.year}"

    tx = slide.shapes.add_textbox(0, H - Inches(4.3), W, Inches(0.4))
    p = tx.text_frame.paragraphs[0]
    p.text = f"Edición: {fecha_str}"
    p.font.size = FUENTE_FECHA
    p.font.color.rgb = COLOR_GRIS_DISCRETO
    p.alignment = PP_ALIGN.CENTER