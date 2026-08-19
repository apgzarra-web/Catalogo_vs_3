"""
MODULOS_1/agrupar_productos_sin_imagen.py
------------------------------------------
Separa los productos sin imagen del resto para su tratamiento especial.

Cambios respecto a la versión anterior:
  - _clean reemplazado por utils/texto.limpiar
  - tiene_imagen reemplazado por utils/imagenes.tiene_imagen
  - Split de promo centralizado y robusto (acepta 2+ partes)
  - 'out' renombrado a 'resultado'
  - Claves en mayúsculas como fallback documentadas
"""

import logging

from scripts_PyQt6.utils.texto import limpiar, obtener_str
from scripts_PyQt6.utils.imagenes import tiene_imagen

logger = logging.getLogger(__name__)


def agrupar_productos_sin_imagen(productos: list, imagenes_disponibles: dict) -> list:
    """
    Recorre la lista de productos y devuelve solo los que NO tienen imagen disponible.
    Cada elemento del resultado es un dict normalizado listo para dibujar_tabla_sin_imagen.
    """
    resultado = []

    for prod in productos:
        codigo = obtener_str(prod, "codigo", "CODIGO", "id")

        if tiene_imagen(codigo, imagenes_disponibles):
            continue  # tiene imagen → va al grid, no a la tabla

        desc         = obtener_str(prod, "descripcion", "DESCRIPCION")
        uds          = obtener_str(prod, "unidades",    "UNIDADES")
        precio       = limpiar(prod.get("precio") or prod.get("PRECIO"))

        resultado.append({
            "codigo":      codigo,
            "descripcion": desc,
            "unidades":    uds,
            "precio":      precio,
            "promocion":   limpiar(prod.get("promocion")),
            "sin_cargo":   limpiar(prod.get("sin_cargo")),
        })

    return resultado