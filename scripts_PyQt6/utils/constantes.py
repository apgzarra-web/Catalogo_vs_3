"""
utils/constantes.py
-------------------
Constantes compartidas de rutas de logos, colores corporativos y tamaños de fuente.
Centraliza valores que antes estaban hardcodeados y duplicados en:
  - crear_slide_titulo.py      (LOGO_ZARRACINA, LOGO_GRUPO, LOGO_RIOJA, colores)
  - crear_slide_proveedor.py   (LOGO_ZARRACINA, RUTA_LOGOS, colores)
  - generador_indice.py        (LOGO_ZARRACINA, RUTA_LOGOS, colores)
  - pintar_grid_productos.py   (colores, tamaños)
  - dibujar_tabla_sin_imagen.py (colores, tamaños)
"""

import os
from pptx.dml.color import RGBColor
from pptx.util import Pt, Inches

from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_PROVEEDORES

# Alias explícito como string para ConfigPresentacion
CARPETA_LOGOS_PROVEEDORES_STR = CARPETA_LOGOS_PROVEEDORES


# ---------------------------------------------------------------------------
# Rutas de logos corporativos
# ---------------------------------------------------------------------------
# Antes: os.path.join(CARPETA_LOGOS_PROVEEDORES, "160741.png") en 3 archivos
# Ahora: importar desde aquí

LOGO_ZARRACINA  = os.path.join(CARPETA_LOGOS_PROVEEDORES, "160741.png")
LOGO_GRUPO      = os.path.join(CARPETA_LOGOS_PROVEEDORES, "60741.png")
LOGO_RIOJA      = os.path.join(CARPETA_LOGOS_PROVEEDORES, "70133.png")


# ---------------------------------------------------------------------------
# Colores corporativos
# ---------------------------------------------------------------------------

# Textos generales
COLOR_TITULO          = RGBColor(50, 50, 50)     # gris oscuro — títulos principales
COLOR_TEXTO           = RGBColor(40, 40, 40)     # gris muy oscuro — cuerpo de texto
COLOR_NOMBRE          = RGBColor(40, 40, 40)     # alias de COLOR_TEXTO — nombre producto en grid
COLOR_GRIS_DISCRETO   = RGBColor(120, 120, 120)  # gris — fechas, notas secundarias

# Identidad corporativa
COLOR_ORO             = RGBColor(184, 134, 11)   # oro viejo — fundación / cabecera
COLOR_CORPORATIVO     = RGBColor(100, 50, 0)     # marrón — nombre proveedor en slide
COLOR_AZUL_OSCURO     = RGBColor(0, 32, 96)      # azul marino — índice items
COLOR_AZUL            = RGBColor(0, 102, 204)    # azul — slogan / enlaces

# Precios y promociones
COLOR_PRECIO          = RGBColor(0, 128, 0)      # verde — precio normal
COLOR_PROMO_FONDO     = RGBColor(0, 160, 0)      # verde más vivo — badge promoción
COLOR_PROMO_BORDE     = RGBColor(0, 120, 0)      # verde oscuro — borde badge
COLOR_PROMO_TEXTO     = RGBColor(255, 255, 255)  # blanco — texto sobre badge

# Tabla sin imagen
COLOR_CABECERA_FONDO  = RGBColor(60, 60, 60)     # gris oscuro — cabecera tabla
COLOR_CABECERA_TEXTO  = RGBColor(255, 255, 255)  # blanco — texto cabecera tabla
COLOR_FILA_ALTERNA    = RGBColor(245, 245, 245)  # gris muy claro — filas pares
COLOR_SEPARADOR       = RGBColor(220, 220, 220)  # gris claro — líneas separadoras grid

# Hipervínculos
COLOR_LINK            = RGBColor(0, 0, 255)      # azul puro — enlaces web


# ---------------------------------------------------------------------------
# Tamaños de fuente
# ---------------------------------------------------------------------------

FUENTE_TITULO_PORTADA      = Pt(48)   # título principal de la portada
FUENTE_FUNDACION           = Pt(11)   # "Productores desde 1857"
FUENTE_SLOGAN_PORTADA      = Pt(12)   # slogan pie de portada
FUENTE_FECHA               = Pt(10)   # fecha edición portada

FUENTE_TITULO_PROVEEDOR    = Pt(22)   # nombre proveedor en slide base
FUENTE_TITULO_INDICE       = Pt(26)   # "ÍNDICE DE CONTENIDOS"
FUENTE_ITEM_INDICE_NORMAL  = Pt(12)   # item índice — pocos proveedores
FUENTE_ITEM_INDICE_COMPACTO = Pt(10)  # item índice — muchos proveedores (>30)
FUENTE_BOTON_VOLVER        = Pt(9)    # botón "🏠 ÍNDICE"

FUENTE_NOMBRE_PRODUCTO     = Pt(7.5)  # nombre producto en grid
FUENTE_PRECIO              = Pt(9)    # precio en grid
FUENTE_LINK                = Pt(7)    # enlace web en grid
FUENTE_BADGE_PROMO         = Pt(9)    # texto badge promoción

FUENTE_CABECERA_TABLA      = Pt(9)    # cabecera tabla sin imagen
FUENTE_DATO_TABLA          = Pt(8.5)  # datos tabla sin imagen


# ---------------------------------------------------------------------------
# Dimensiones de layout (presentación vertical 7.5" x 10")
# ---------------------------------------------------------------------------

SLIDE_WIDTH  = Inches(7.5)
SLIDE_HEIGHT = Inches(10.0)

# Grid de productos
GRID_COLS           = 4
GRID_FILAS          = 3
MAX_PRODUCTOS_SLIDE = GRID_COLS * GRID_FILAS   # 12
MAX_FILAS_TABLA     = 22                        # filas por slide en tabla sin imagen

# Posiciones fijas de cabecera en slides de proveedor
LOGO_PROVEEDOR_LEFT  = Inches(0.3)
LOGO_PROVEEDOR_TOP   = Inches(0.2)
LOGO_PROVEEDOR_WIDTH = Inches(1.2)

LOGO_ZARRACINA_LEFT  = Inches(6.0)
LOGO_ZARRACINA_TOP   = Inches(0.2)
LOGO_ZARRACINA_WIDTH = Inches(1.2)

TITULO_PROVEEDOR_TOP = Inches(1.4)