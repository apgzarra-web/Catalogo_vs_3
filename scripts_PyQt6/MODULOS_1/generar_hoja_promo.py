"""
MODULOS_1/generar_hoja_promo.py
--------------------------------
Generador de la hoja PPTX promocional.

Estructura de cada slide:
  - Cabecera: logos corporativos + nombre promoción + fechas
  - Grid de productos con precio tachado y precio nuevo
  - Recuadro de observaciones al pie (si hay texto)
"""

import logging
import os

from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree

from scripts_PyQt6.MODULOS_1.generar_formato_presentacion import generar_powerpoint_vertical
from scripts_PyQt6.MODULOS_1.pintar_grid_productos import insert_image_contain, _emu
from scripts_PyQt6.utils.constantes import (
    LOGO_ZARRACINA, LOGO_GRUPO,
    COLOR_CORPORATIVO, COLOR_PRECIO,
    FUENTE_TITULO_PROVEEDOR,
)
from scripts_PyQt6.utils.calculos_promo import calcular_precio_nuevo, descripcion_promo
from scripts_PyQt6.utils.formato import formatear_euro

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constantes de layout
# ---------------------------------------------------------------------------

GRID_LEFT   = Inches(0.3)
GRID_TOP    = Inches(2.0)
GRID_WIDTH  = Inches(7.0)
GRID_HEIGHT = Inches(7.2)
PADDING     = Inches(0.05)

COLS = 4
FILAS = 3
MAX_PRODS = COLS * FILAS

IMG_RATIO  = 0.65   # 65% de la celda para imagen
COLOR_GRIS = RGBColor(150, 150, 150)
COLOR_ROJO = RGBColor(180, 0, 0)
COLOR_VERDE = RGBColor(0, 128, 0)
COLOR_PROMO_FONDO = RGBColor(0, 160, 0)
COLOR_PROMO_TEXTO = RGBColor(255, 255, 255)

OBS_TOP    = Inches(9.3)
OBS_HEIGHT = Inches(0.6)


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def generar_hoja_promocional(promocion, imagenes_disponibles: dict, ruta_salida: str):
    """
    Genera el PPTX de la hoja promocional para la promoción dada.
    Solo incluye productos que tienen imagen disponible.
    """
    prs = generar_powerpoint_vertical()
    W   = prs.slide_width

    # Filtrar líneas con imagen disponible
    lineas_con_imagen = [
        linea for linea in promocion.lineas
        if str(linea.producto.codigo) in imagenes_disponibles
           and os.path.exists(imagenes_disponibles[str(linea.producto.codigo)])
    ]

    if not lineas_con_imagen:
        logger.warning("Ningún producto de la promoción tiene imagen disponible.")

    # Dividir en bloques de MAX_PRODS
    bloques = [
        lineas_con_imagen[i:i + MAX_PRODS]
        for i in range(0, max(len(lineas_con_imagen), 1), MAX_PRODS)
    ]

    for bloque in bloques:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        _dibujar_cabecera(slide, prs, promocion)
        _dibujar_grid_promo(slide, bloque, imagenes_disponibles)
        if promocion.observaciones:
            _dibujar_observaciones(slide, W, promocion.observaciones)

    prs.save(ruta_salida)
    logger.info("Hoja promocional guardada: %s", ruta_salida)


# ---------------------------------------------------------------------------
# Cabecera
# ---------------------------------------------------------------------------

def _dibujar_cabecera(slide, prs, promocion):
    W = prs.slide_width

    # Logo izquierda
    if os.path.exists(LOGO_GRUPO):
        slide.shapes.add_picture(LOGO_GRUPO, Inches(0.3), Inches(0.2), height=Inches(0.8))

    # Logo derecha
    if os.path.exists(LOGO_ZARRACINA):
        slide.shapes.add_picture(LOGO_ZARRACINA, Inches(6.0), Inches(0.2), width=Inches(1.2))

    # Nombre de la promoción
    tx = slide.shapes.add_textbox(Inches(1.8), Inches(0.15), Inches(3.8), Inches(0.6))
    p  = tx.text_frame.paragraphs[0]
    p.text = promocion.nombre.upper()
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = COLOR_CORPORATIVO
    p.alignment = PP_ALIGN.CENTER

    # Fechas
    tx2 = slide.shapes.add_textbox(Inches(1.8), Inches(0.75), Inches(3.8), Inches(0.4))
    p2  = tx2.text_frame.paragraphs[0]
    p2.text = (f"{promocion.fecha_inicio.strftime('%d/%m/%Y')} — "
               f"{promocion.fecha_fin.strftime('%d/%m/%Y')}")
    p2.font.size = Pt(11)
    p2.font.color.rgb = RGBColor(80, 80, 80)
    p2.alignment = PP_ALIGN.CENTER


# ---------------------------------------------------------------------------
# Grid de productos
# ---------------------------------------------------------------------------

def _dibujar_grid_promo(slide, lineas, imagenes_disponibles):
    if not lineas:
        return

    cell_w = GRID_WIDTH  / COLS
    cell_h = GRID_HEIGHT / FILAS
    img_h  = cell_h * IMG_RATIO
    txt_h  = cell_h - img_h

    for idx, linea in enumerate(lineas):
        p         = linea.producto
        codigo    = str(p.codigo)
        ruta_img  = imagenes_disponibles.get(codigo)

        fila_grid = idx // COLS
        col_grid  = idx % COLS

        cell_left = GRID_LEFT + cell_w * col_grid
        cell_top  = GRID_TOP  + cell_h * fila_grid

        # Imagen
        if ruta_img and os.path.exists(ruta_img):
            insert_image_contain(
                slide, ruta_img,
                box_left=cell_left, box_top=cell_top,
                box_w=cell_w, box_h=img_h,
                pad=PADDING, valign="bottom", halign="center"
            )

        # Nombre
        nombre = p.nombre or ""
        if len(nombre) > 35:
            nombre = nombre[:34] + "…"

        tx_nombre = slide.shapes.add_textbox(
            _emu(cell_left + PADDING),
            _emu(cell_top + img_h),
            _emu(cell_w - 2 * PADDING),
            _emu(txt_h * 0.38)
        )
        pn = tx_nombre.text_frame.paragraphs[0]
        pn.text = nombre
        pn.font.size = Pt(7)
        pn.font.bold = True
        pn.font.color.rgb = RGBColor(40, 40, 40)

        # Precios
        tarifa  = p.precio or 0.0
        p_nuevo = calcular_precio_nuevo(
            tipo=linea.tipo,
            precio_tarifa=tarifa,
            uds_compra=linea.uds_compra,
            uds_regalo=linea.uds_regalo,
            descuento_pct=linea.descuento_pct,
            precio_fijo=linea.precio_fijo,
        )

        precio_top = _emu(cell_top + img_h + txt_h * 0.38)
        precio_w   = _emu(cell_w - 2 * PADDING)
        precio_h   = _emu(txt_h * 0.30)

        # Precio tachado (tarifa original)
        tx_tarifa = slide.shapes.add_textbox(
            _emu(cell_left + PADDING), precio_top, precio_w, precio_h
        )
        _texto_tachado(tx_tarifa, f"€{tarifa:.2f}", Pt(8), COLOR_GRIS)

        # Precio nuevo en verde
        if p_nuevo is not None:
            tx_nuevo = slide.shapes.add_textbox(
                _emu(cell_left + PADDING),
                _emu(cell_top + img_h + txt_h * 0.62),
                precio_w, precio_h
            )
            pv = tx_nuevo.text_frame.paragraphs[0]
            pv.text = f"€{p_nuevo:.2f}"
            pv.font.size = Pt(10)
            pv.font.bold = True
            pv.font.color.rgb = COLOR_VERDE

        # Badge de tipo de promoción
        desc = descripcion_promo(
            tipo=linea.tipo,
            uds_compra=linea.uds_compra,
            uds_regalo=linea.uds_regalo,
            descuento_pct=linea.descuento_pct,
        )
        if desc:
            from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
            badge_w = _emu(Inches(0.6))
            badge_h = _emu(Inches(0.25))
            badge_l = _emu(cell_left + cell_w - PADDING - Inches(0.65))
            badge_t = _emu(cell_top + img_h + txt_h * 0.60)

            badge = slide.shapes.add_shape(
                MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                badge_l, badge_t, badge_w, badge_h
            )
            badge.fill.solid()
            badge.fill.fore_color.rgb = COLOR_PROMO_FONDO
            badge.line.color.rgb = RGBColor(0, 120, 0)
            tf = badge.text_frame
            tf.text = desc
            pb = tf.paragraphs[0]
            pb.font.size = Pt(8)
            pb.font.bold = True
            pb.font.color.rgb = COLOR_PROMO_TEXTO
            pb.alignment = PP_ALIGN.CENTER


# ---------------------------------------------------------------------------
# Texto tachado
# ---------------------------------------------------------------------------

def _texto_tachado(textbox, texto: str, size: Pt, color: RGBColor):
    """Añade texto tachado en un textbox usando XML directo de OOXML."""
    tf = textbox.text_frame
    tf.clear()
    p  = tf.paragraphs[0]
    run = p.add_run()
    run.text = texto
    run.font.size = size
    run.font.color.rgb = color

    # Añadir strike via XML
    rPr = run._r.get_or_add_rPr()
    strike = etree.SubElement(rPr, qn('a:strike'))
    strike.set('val', 'sngStrike')


# ---------------------------------------------------------------------------
# Observaciones al pie
# ---------------------------------------------------------------------------

def _dibujar_observaciones(slide, W, texto: str):
    from pptx.util import Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE

    # Recuadro de fondo vacío
    rect = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(0.3), OBS_TOP,
        W - Inches(0.6), OBS_HEIGHT
    )
    rect.fill.solid()
    rect.fill.fore_color.rgb = RGBColor(245, 245, 245)
    rect.line.color.rgb = RGBColor(180, 180, 180)
    rect.text_frame.text = ""

    # Textbox encima — alineado arriba izquierda
    tx = slide.shapes.add_textbox(
        Inches(0.4), OBS_TOP + Inches(0.05),
        W - Inches(0.8), OBS_HEIGHT - Inches(0.1)
    )
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"Observaciones: {texto}"
    p.font.size = Pt(8)
    p.font.color.rgb = RGBColor(80, 80, 80)
    p.font.italic = True
