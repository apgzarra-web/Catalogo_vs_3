"""
MODULOS_1/config_presentacion.py
---------------------------------
Dataclass de configuración para todos los módulos de generación PPTX.

Centraliza rutas, colores y opciones que antes estaban hardcodeadas
y dispersas en crear_slide_titulo, crear_slide_proveedor y generador_indice.

Uso:
    from scripts_PyQt6.MODULOS_1.config_presentacion import ConfigPresentacion

    cfg = ConfigPresentacion()          # valores por defecto
    cfg = ConfigPresentacion(           # personalizado
        incluir_precios=False,
        incluir_promos=False,
    )
"""

from dataclasses import dataclass, field
from scripts_PyQt6.utils.constantes import (
    LOGO_ZARRACINA,
    LOGO_GRUPO,
    LOGO_RIOJA,
    CARPETA_LOGOS_PROVEEDORES_STR,
    GRID_COLS,
    GRID_FILAS,
    MAX_PRODUCTOS_SLIDE,
    MAX_FILAS_TABLA,
    SLIDE_WIDTH,
    SLIDE_HEIGHT,
)


@dataclass
class ConfigPresentacion:
    """
    Configuración completa para la generación de una presentación PPTX.

    Agrupa:
      - Opciones de contenido (precios, promos, imágenes)
      - Rutas de logos corporativos
      - Parámetros de grid y tabla
      - Rutas de salida e imágenes
    """

    # ------------------------------------------------------------------
    # Opciones de contenido (vienen del diálogo de opciones del usuario)
    # ------------------------------------------------------------------
    incluir_imagenes:   bool = True
    incluir_sin_imagen: bool = True
    incluir_precios:    bool = True
    incluir_promos:     bool = True
    incluir_titulo:     bool = True

    # ------------------------------------------------------------------
    # Rutas de trabajo
    # ------------------------------------------------------------------
    ruta_salida:    str = ""
    ruta_imagenes:  str = ""

    # ------------------------------------------------------------------
    # Logos corporativos fijos
    # ------------------------------------------------------------------
    logo_zarracina: str = field(default_factory=lambda: LOGO_ZARRACINA)
    logo_grupo:     str = field(default_factory=lambda: LOGO_GRUPO)
    logo_rioja:     str = field(default_factory=lambda: LOGO_RIOJA)
    carpeta_logos_proveedores: str = field(default_factory=lambda: CARPETA_LOGOS_PROVEEDORES_STR)

    # ------------------------------------------------------------------
    # Parámetros de grid de productos
    # ------------------------------------------------------------------
    cols:               int   = GRID_COLS           # 4
    filas:              int   = GRID_FILAS          # 3
    max_productos_slide: int  = MAX_PRODUCTOS_SLIDE  # 12
    max_filas_tabla:    int   = MAX_FILAS_TABLA      # 22

    # ------------------------------------------------------------------
    # Dimensiones de slide
    # ------------------------------------------------------------------
    slide_width:  object = field(default_factory=lambda: SLIDE_WIDTH)
    slide_height: object = field(default_factory=lambda: SLIDE_HEIGHT)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def get(self, clave: str, default=None):
        """
        Compatibilidad con el patrón opciones.get() usado en módulos existentes.
        Permite pasar ConfigPresentacion donde antes se pasaba un dict de opciones.
        """
        return getattr(self, clave, default)