"""
utils/imagenes.py
-----------------
Helpers de búsqueda y verificación de imágenes/logos.
Centraliza lógica que antes estaba duplicada en:
  - familias_tab.py          (EXTENSIONES_LOGO + bucle inline)
  - proveedores_tab.py       (EXTENSIONES_LOGO + bucle inline)
  - crear_slide_proveedor.py (buscar_logo_proveedor)
  - agrupar_sin_imagen.py    (comprobación inline)
  - cargar_imagenes_productos.py (glob + extensiones)
"""

import logging
import os
from pathlib import Path


logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Extensiones soportadas
# ---------------------------------------------------------------------------

EXTENSIONES_IMAGEN = {".jpg", ".jpeg", ".png"}


# ---------------------------------------------------------------------------
# Búsqueda de archivos de imagen
# ---------------------------------------------------------------------------

def buscar_imagen(nombre_base: str | None, carpeta: str) -> str | None:
    """
    Busca un archivo de imagen en `carpeta` probando todas las extensiones
    soportadas. Insensible a mayúsculas en la extensión.

    Si `nombre_base` ya incluye extensión, prueba directamente ese archivo.
    Devuelve la ruta completa si existe, None en caso contrario.

    Reemplaza buscar_logo_proveedor() de crear_slide_proveedor.py
    y los bucles inline de familias_tab / proveedores_tab.

    >>> buscar_imagen(None, "/ruta") is None
    True
    >>> buscar_imagen("", "/ruta") is None
    True
    """
    if not nombre_base:
        return None

    carpeta_path = Path(carpeta)

    # Si ya tiene extensión conocida, probar directamente
    sufijo = Path(nombre_base).suffix.lower()
    if sufijo in EXTENSIONES_IMAGEN:
        ruta = carpeta_path / nombre_base
        return str(ruta) if ruta.exists() else None

    # Sin extensión: probar todas las soportadas
    for ext in (".png", ".jpg", ".jpeg"):
        ruta = carpeta_path / f"{nombre_base}{ext}"
        if ruta.exists():
            return str(ruta)

    return None


def tiene_imagen(codigo: str, imagenes_disponibles: dict) -> bool:
    """
    Comprueba si existe una imagen para `codigo` en el dict de imágenes cargadas.
    Verifica además que el archivo realmente exista en disco.

    Reemplaza la comprobación inline duplicada en:
      - agrupar_productos_sin_imagen.py
      - pintar_grid_productos.py

    >>> tiene_imagen("ABC", {"ABC": "/ruta/ABC.jpg"})  # doctest: +SKIP
    True  # solo si el archivo existe en disco
    """
    ruta = imagenes_disponibles.get(str(codigo).strip())
    return bool(ruta and os.path.exists(ruta))


# ---------------------------------------------------------------------------
# Carga masiva de imágenes desde carpeta
# ---------------------------------------------------------------------------

def cargar_imagenes_desde_carpeta(ruta_carpeta: str) -> dict[str, str]:
    """
    Escanea `ruta_carpeta` y devuelve un dict {codigo: ruta_completa}
    para todos los archivos de imagen encontrados.

    - Insensible a mayúsculas en extensión (.JPG, .PNG, etc.)
    - Registra advertencia si hay códigos duplicados entre extensiones
    - Registra advertencia si la carpeta no existe

    Reemplaza cargar_imagenes_productos() de cargar_imagenes_productos.py.
    """
    carpeta = Path(ruta_carpeta)

    if not carpeta.exists():
        logger.warning("Carpeta de imágenes no encontrada: %s", ruta_carpeta)
        return {}

    imagenes: dict[str, str] = {}

    for archivo in carpeta.iterdir():
        if archivo.suffix.lower() not in EXTENSIONES_IMAGEN:
            continue

        codigo = archivo.stem

        if codigo in imagenes:
            logger.warning(
                "Imagen duplicada para código '%s': %s sobreescribe %s",
                codigo, archivo, imagenes[codigo]
            )

        imagenes[codigo] = str(archivo)

    logger.info("Imágenes cargadas: %d archivos en '%s'", len(imagenes), ruta_carpeta)
    return imagenes