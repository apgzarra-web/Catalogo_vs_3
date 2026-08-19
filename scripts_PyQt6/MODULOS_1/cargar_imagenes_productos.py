"""
MODULOS_1/cargar_imagenes_productos.py
----------------------------------------
Punto de entrada para cargar imágenes de productos.

cargar_imagenes_desde_carpeta
  - Este módulo es ahora un wrapper de una línea para mantener compatibilidad
    con los imports existentes en generar_catalogo.py
  - print reemplazado por logging (en utils/imagenes)
  - Detección de duplicados y carpeta inexistente en utils/imagenes
"""

from scripts_PyQt6.utils.imagenes import cargar_imagenes_desde_carpeta


def cargar_imagenes_productos(ruta_carpeta: str) -> dict[str, str]:
    """
    Escanea la carpeta de imágenes de productos y devuelve {codigo: ruta_completa}.
    Wrapper de utils/imagenes.cargar_imagenes_desde_carpeta para compatibilidad.
    """
    return cargar_imagenes_desde_carpeta(ruta_carpeta)