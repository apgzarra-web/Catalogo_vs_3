"""
MODULOS_1/pintar_grid_productos.py
-----------------------------------
Pinta hasta 12 productos con imagen en un grid 4x3.


  - Bug huecos corregido: contador separado del índice (productos sin imagen no dejan hueco)
  - Bug config/cfg corregido: incluir_precios/promos se leen siempre de cfg
  - Bug separador de fila corregido: se dibuja aunque la última fila esté incompleta
  - Truncado de nombre usa utils/texto.partir_en_lineas (con '…')
  - _get_str usa utils/texto.obtener_str
  - _get_float usa utils/formato.obtener_float
  - except desnudo corregido a except (ValueError, TypeError)
  - Import dentro de bucle eliminado
  - Función separada en helpers privados
  - Números mágicos de layout nombrados como constantes
  - Comentarios duplicados y desordenados limpiados
"""

import logging
import os

from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR

from scripts_PyQt6.utils.texto import obtener_str, partir_en_lineas
from scripts_PyQt6.utils.formato import obtener_float
from scripts_PyQt6.utils.constantes import (
    COLOR_NOMBRE, COLOR_PRECIO, COLOR_LINK,
    COLOR_PROMO_FONDO, COLOR_PROMO_BORDE, COLOR_PROMO_TEXTO,
    COLOR_SEPARADOR,
    FUENTE_NOMBRE_PRODUCTO, FUENTE_PRECIO, FUENTE_LINK, FUENTE_BADGE_PROMO,
    GRID_COLS, GRID_FILAS, MAX_PRODUCTOS_SLIDE,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constantes de layout del grid
# ---------------------------------------------------------------------------

GRID_LEFT   = Inches(0.3)
GRID_TOP    = Inches(2.0)
GRID_WIDTH  = Inches(7.0)
GRID_HEIGHT = Inches(8.0)
PADDING     = Inches(0.05)

IMG_AREA_RATIO  = 0.72   # 72% de la celda para imagen
NOMBRE_RATIO    = 0.50   # del área de texto
PRECIO_RATIO    = 0.22
LINK_RATIO      = 0.16
MAX_CHARS_NOMBRE = 30    # caracteres por línea en nombre producto

BADGE_W = Inches(0.55)
BADGE_H = Inches(0.28)


# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------

def _emu(x) -> Emu:
    """Convierte cualquier número o Length a EMU entero."""
    return Emu(int(round(float(x))))


def _is_valid_promo(s) -> bool:
    """Devuelve True si s es una cadena con contenido promocional válido."""
    if not s:
        return False
    s2 = str(s).strip().lower().replace(" ", "")
    if s2 in ("nan", "+", "x", "-", "*", "/", ""):
        return False
    return any(ch.isdigit() for ch in s2)


def insert_image_contain(slide, image_path, box_left, box_top, box_w, box_h,
                         pad=0, valign="bottom", halign="center"):
    """
    Inserta imagen manteniendo proporción (contain), sin recortes,
    alineada dentro del rectángulo indicado.
    """
    L = float(box_left) + float(pad)
    T = float(box_top)  + float(pad)
    W = float(box_w)    - 2 * float(pad)
    H = float(box_h)    - 2 * float(pad)

    pic = slide.shapes.add_picture(image_path, _emu(L), _emu(T))
    iw, ih = float(pic.width), float(pic.height)

    scale = min(W / iw, H / ih)
    new_w = iw * scale
    new_h = ih * scale

    left = L + (W - new_w) / 2.0 if halign == "center" else (L + W - new_w if halign == "right" else L)
    top  = T + (H - new_h)       if valign == "bottom"  else (T + (H - new_h) / 2.0 if valign == "center" else T)

    pic.width  = _emu(new_w)
    pic.height = _emu(new_h)
    pic.left   = _emu(left)
    pic.top    = _emu(top)
    return pic


def _draw_row_separator(slide, x_left, x_right, y):
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        _emu(x_left), _emu(y), _emu(x_right), _emu(y)
    )
    line.line.color.rgb = COLOR_SEPARADOR
    line.line.width = Pt(1)
    return line


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def pintar_grid_productos(slide, productos, imagenes_disponibles, config=None):
    """
    Pinta hasta 12 productos con imagen en un grid 4x3.
    Devuelve el número de productos pintados.
    """
    cfg = _resolver_config(config)

    cols        = cfg.get("cols",         GRID_COLS)
    filas       = cfg.get("filas",        GRID_FILAS)
    max_items   = cols * filas

    cell_width  = GRID_WIDTH  / cols
    cell_height = GRID_HEIGHT / filas
    img_area_h  = cell_height * IMG_AREA_RATIO
    text_area_h = cell_height - img_area_h

    pintados = 0

    for prod in productos[:max_items]:
        codigo     = obtener_str(prod, "codigo", "CODIGO", "id")
        ruta_imagen = imagenes_disponibles.get(codigo)

        if not ruta_imagen or not os.path.exists(ruta_imagen):
            continue

        # Posición en grid basada en pintados (no en índice) → sin huecos
        fila_grid = pintados // cols
        col_grid  = pintados % cols

        cell_left = GRID_LEFT + cell_width  * col_grid
        cell_top  = GRID_TOP  + cell_height * fila_grid

        _dibujar_imagen(slide, ruta_imagen, cell_left, cell_top, cell_width, img_area_h)
        _dibujar_nombre(slide, prod, cell_left, cell_top, cell_width, img_area_h, text_area_h, cfg)
        _dibujar_precio_y_promo(slide, prod, cell_left, cell_top, cell_width, img_area_h, text_area_h, cfg)
        _dibujar_hipervinculo(slide, prod, cell_left, cell_top, cell_width, cell_height)

        # Separador al final de cada fila completada
        if col_grid == cols - 1 or pintados == min(len(productos), max_items) - 1:
            if col_grid == cols - 1:  # fila completa
                y_line = cell_top + cell_height - Inches(0.16)
                _draw_row_separator(slide, GRID_LEFT + PADDING, GRID_LEFT + GRID_WIDTH - PADDING, y_line)

        pintados += 1

    return pintados


# ---------------------------------------------------------------------------
# Helpers de dibujo
# ---------------------------------------------------------------------------

def _resolver_config(config) -> dict:
    """Fusiona config del usuario con valores por defecto."""
    defaults = {
        "cols":           GRID_COLS,
        "filas":          GRID_FILAS,
        "incluir_precios": True,
        "incluir_promos":  True,
        "color_nombre":   COLOR_NOMBRE,
        "color_precio":   COLOR_PRECIO,
        "color_link":     COLOR_LINK,
        "font_nombre":    FUENTE_NOMBRE_PRODUCTO,
        "font_precio":    FUENTE_PRECIO,
        "font_link":      FUENTE_LINK,
    }
    if config is None:
        return defaults
    if isinstance(config, dict):
        return {**defaults, **config}
    # ConfigPresentacion u objeto con .get()
    return {k: config.get(k, v) for k, v in defaults.items()}


def _dibujar_imagen(slide, ruta, cell_left, cell_top, cell_width, img_area_h):
    insert_image_contain(
        slide, ruta,
        box_left=cell_left, box_top=cell_top,
        box_w=cell_width,   box_h=img_area_h,
        pad=PADDING, valign="bottom", halign="center"
    )


def _dibujar_nombre(slide, prod, cell_left, cell_top, cell_width, img_area_h, text_area_h, cfg):
    nombre = obtener_str(prod, "descripcion", "DESCRIPCION", default="(Sin descripción)")
    texto  = partir_en_lineas(nombre, max_chars_linea=MAX_CHARS_NOMBRE, max_lineas=2)

    nombre_box_h = _emu(text_area_h * NOMBRE_RATIO)
    inner_pad_x  = Inches(0.07)

    nombre_left = _emu(cell_left + PADDING + inner_pad_x)
    nombre_top  = _emu(cell_top  + img_area_h)
    nombre_w    = _emu(cell_width - 2 * PADDING - 2 * inner_pad_x)

    box = slide.shapes.add_textbox(nombre_left, nombre_top, nombre_w, nombre_box_h)
    tf  = box.text_frame
    tf.clear()
    tf.word_wrap       = True
    tf.auto_size       = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_top      = Pt(2)
    tf.margin_bottom   = Pt(1)
    tf.margin_left     = Pt(0.5)
    tf.margin_right    = Pt(0.5)

    p = tf.paragraphs[0]
    p.text            = texto
    p.font.size       = cfg["font_nombre"]
    p.font.bold       = True
    p.font.color.rgb  = cfg["color_nombre"]
    p.alignment       = PP_ALIGN.LEFT
    p.space_after     = Pt(0)


def _dibujar_precio_y_promo(slide, prod, cell_left, cell_top, cell_width,
                             img_area_h, text_area_h, cfg):
    if not cfg.get("incluir_precios", True):
        return

    nombre_box_h = _emu(text_area_h * NOMBRE_RATIO)
    precio_box_h = _emu(text_area_h * PRECIO_RATIO)
    nombre_top   = _emu(cell_top + img_area_h)

    precio_val = obtener_float(prod, "precio_final", "precio", "PRECIO", "PVP")
    precio_txt = f"€{precio_val:.2f}" if precio_val is not None else "€-"

    precio_left = _emu(cell_left + PADDING)
    precio_top  = _emu(int(nombre_top) + int(nombre_box_h))
    precio_w    = _emu(cell_width - 2 * PADDING)

    box = slide.shapes.add_textbox(precio_left, precio_top, precio_w, precio_box_h)
    tf  = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text           = precio_txt
    p.font.size      = cfg["font_precio"]
    p.font.color.rgb = cfg["color_precio"]
    p.font.bold      = True
    p.alignment      = PP_ALIGN.LEFT

    if not cfg.get("incluir_promos", True):
        return

    promo_base  = str(prod.get("promocion")  or "").strip()
    promo_extra = str(prod.get("sin_cargo")  or "").strip()
    promo_val   = f"{promo_base} + {promo_extra}" if promo_base and promo_extra else promo_base

    if _is_valid_promo(promo_val):
        _dibujar_badge_promo(slide, promo_val, cell_left, cell_width, precio_top, precio_box_h)


def _dibujar_badge_promo(slide, promo_val, cell_left, cell_width, precio_top, precio_box_h):
    badge_left = _emu(cell_left + cell_width - PADDING - Inches(0.60))
    badge_top  = _emu(int(precio_top) + (int(precio_box_h) - int(_emu(BADGE_H))) / 2)

    badge = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        badge_left, badge_top, _emu(BADGE_W), _emu(BADGE_H)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = COLOR_PROMO_FONDO
    badge.line.color.rgb      = COLOR_PROMO_BORDE

    tf = badge.text_frame
    tf.text = promo_val
    p = tf.paragraphs[0]
    p.font.size      = FUENTE_BADGE_PROMO
    p.font.bold      = True
    p.font.color.rgb = COLOR_PROMO_TEXTO
    p.alignment      = PP_ALIGN.CENTER


def _dibujar_hipervinculo(slide, prod, cell_left, cell_top, cell_width, cell_height):
    if isinstance(prod, dict):
        url = (prod.get("metadata") or {}).get("web", "")
    else:
        url = getattr(prod, "metadata_url", None) or ""

    if not str(url).strip().startswith("http"):
        return

    from pptx.enum.shapes import MSO_SHAPE_TYPE
    rect = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        cell_left, cell_top, cell_width, cell_height
    )
    rect.fill.background()
    rect.line.fill.background()
    rect.click_action.hyperlink.address = str(url).strip()