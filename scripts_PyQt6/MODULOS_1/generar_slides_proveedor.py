"""
MODULOS_1/generar_slides_proveedor.py
--------------------------------------
Orquesta la generación de slides para un proveedor.

C
  - Bug código None corregido en filtrado de productos con imagen
  - Bug config/cfg corregido — se usa cfg consistentemente
  - Lógica de posicionamiento de tabla extraída a _insertar_tabla_en_slide
  - Mutación implícita de slides_creadas documentada
  - _crear_slides_solo_tabla con nombres de variable legibles
  - Constantes MAX_PRODUCTOS_SLIDE y MAX_FILAS_TABLA de utils/constantes
  - proveedor_id eliminado del signature de crear_slide_base_proveedor
"""

import logging

from pptx.util import Inches

from scripts_PyQt6.MODULOS_1.crear_slide_proveedor import crear_slide_base_proveedor
from scripts_PyQt6.MODULOS_1.pintar_grid_productos import pintar_grid_productos
from scripts_PyQt6.MODULOS_1.agrupar_productos_sin_imagen import agrupar_productos_sin_imagen
from scripts_PyQt6.MODULOS_1.dibujar_tabla_sin_imagen import dibujar_tabla_sin_imagen
from scripts_PyQt6.utils.constantes import MAX_PRODUCTOS_SLIDE, MAX_FILAS_TABLA

logger = logging.getLogger(__name__)

# Umbrales de posicionamiento de tabla (en número de fotos en la última slide)
_UMBRAL_TABLA_ALTA   = 0   # slide vacía → tabla desde arriba
_UMBRAL_TABLA_MEDIA  = 3   # pocas fotos → tabla en zona media
_UMBRAL_TABLA_BAJA   = 6   # más fotos pero tabla pequeña → tabla abajo
_MAX_FILAS_TABLA_BAJA = 8  # máximo de filas para caber en zona baja


def generar_slides_proveedor(prs, proveedor_id, proveedor_info, productos: list,
                              imagenes_disponibles: dict, opciones=None) -> list:
    """
    Genera todas las slides para un proveedor.
    Devuelve la lista de slides creadas.

    Nota: proveedor_id se mantiene por compatibilidad con el caller (generar_catalogo.py)
    pero no se usa internamente — crear_slide_base_proveedor no lo necesita.
    """
    # 1. Identificar productos sin imagen
    productos_sin_foto = agrupar_productos_sin_imagen(productos, imagenes_disponibles)
    set_sin_foto = {p["codigo"] for p in productos_sin_foto}

    # 2. Filtrar según preferencia del usuario
    incluir_sin_foto = opciones.get("incluir_sin_imagen", True) if opciones else True
    productos_sin_imagen = productos_sin_foto if incluir_sin_foto else []

    # 3. Productos con imagen — excluir los sin foto y los sin código válido
    productos_con_imagen = [
        p for p in productos
        if p.get("codigo") and str(p["codigo"]).strip() not in set_sin_foto
    ]

    # 4. Dividir en bloques de MAX_PRODUCTOS_SLIDE
    bloques = [
        productos_con_imagen[i:i + MAX_PRODUCTOS_SLIDE]
        for i in range(0, len(productos_con_imagen), MAX_PRODUCTOS_SLIDE)
    ]

    # Si solo hay productos sin imagen, crear una slide vacía para alojar la tabla
    if not bloques and productos_sin_imagen:
        bloques = [[]]

    slides_creadas = []

    # 5. Fase 1 — Slides de fotos
    for bloque in bloques:
        slide = crear_slide_base_proveedor(prs, proveedor_info)
        pintar_grid_productos(slide, bloque, imagenes_disponibles, config=opciones)
        slides_creadas.append(slide)

    # 6. Fase 2 — Tabla de productos sin imagen
    if productos_sin_imagen and slides_creadas:
        _insertar_tabla_en_slide(
            prs, proveedor_info, productos_sin_imagen,
            slides_creadas, bloques, opciones
        )

    return slides_creadas


def _insertar_tabla_en_slide(prs, proveedor_info, productos_sin_imagen: list,
                              slides_creadas: list, bloques: list, opciones):
    """
    Decide dónde colocar la tabla de productos sin imagen:
      - Si la última slide tiene pocas fotos → cabe en esa misma slide
      - Si no cabe → crea slides nuevas solo para la tabla
    Muta slides_creadas añadiendo las nuevas slides si es necesario.
    """
    ultima_slide  = slides_creadas[-1]
    num_fotos     = len(bloques[-1]) if bloques else 0
    num_sin_img   = len(productos_sin_imagen)

    if num_fotos == _UMBRAL_TABLA_ALTA:
        top = Inches(1.5)
        dibujar_tabla_sin_imagen(ultima_slide, productos_sin_imagen, top_pos=top, config=opciones)

    elif num_fotos <= _UMBRAL_TABLA_MEDIA:
        top = Inches(4.5)
        dibujar_tabla_sin_imagen(ultima_slide, productos_sin_imagen, top_pos=top, config=opciones)

    elif num_fotos <= _UMBRAL_TABLA_BAJA and num_sin_img <= _MAX_FILAS_TABLA_BAJA:
        top = Inches(7.2)
        dibujar_tabla_sin_imagen(ultima_slide, productos_sin_imagen, top_pos=top, config=opciones)

    else:
        # No cabe en la última slide → slides nuevas solo para tabla
        _crear_slides_solo_tabla(prs, proveedor_info, productos_sin_imagen,
                                  slides_creadas, opciones)


def _crear_slides_solo_tabla(prs, proveedor_info, productos_tabla: list,
                              slides_creadas: list, opciones):
    """
    Crea una o más slides nuevas para alojar la tabla completa.
    Muta slides_creadas añadiendo las nuevas slides.
    """
    bloques_tabla = [
        productos_tabla[i:i + MAX_FILAS_TABLA]
        for i in range(0, len(productos_tabla), MAX_FILAS_TABLA)
    ]

    for bloque in bloques_tabla:
        nueva_slide = crear_slide_base_proveedor(prs, proveedor_info)
        dibujar_tabla_sin_imagen(nueva_slide, bloque, top_pos=Inches(1.5), config=opciones)
        slides_creadas.append(nueva_slide)