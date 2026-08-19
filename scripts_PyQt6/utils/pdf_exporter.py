"""
utils/pdf_exporter.py
---------------------
Conversión ultra-rápida de PPTX y XLSX a PDF usando Office 365.
"""

import logging
import os
import time
from pathlib import Path

logger = logging.getLogger(__name__)


def convertir_pptx_a_pdf(ruta_pptx: str) -> str:
    """
    Convierte un archivo PowerPoint a PDF a máxima velocidad.
    Cierra la aplicación únicamente si no hay más documentos abiertos.
    """
    try:
        import win32com.client
        import pythoncom
    except ImportError:
        raise RuntimeError("pywin32 no está instalado. Ejecuta: pip install pywin32")

    ruta_absoluta = os.path.abspath(ruta_pptx)
    ruta_pdf = str(Path(ruta_absoluta).with_suffix(".pdf"))

    if not os.path.exists(ruta_absoluta):
        raise FileNotFoundError(f"Archivo PPTX no encontrado: {ruta_absoluta}")

    pythoncom.CoInitialize()
    powerpoint = None
    presentacion = None

    try:
        logger.info("Iniciando conversión rápida de PowerPoint: %s", ruta_absoluta)
        
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = True
        powerpoint.WindowState = 2  # ppWindowMinimized
        
        presentacion = powerpoint.Presentations.Open(
            ruta_absoluta, 
            ReadOnly=True, 
            Untitled=False, 
            WithWindow=True
        )
        
        presentacion.SaveAs(ruta_pdf, 32)  # 32 = ppSaveAsPDF
        return ruta_pdf

    except Exception as e:
        logger.error("Error en la conversión de PowerPoint: %s", e)
        raise RuntimeError(f"Fallo al procesar el PowerPoint:\n{e}")

    finally:
        # 1. Asegurar el cierre de la presentación actual
        if presentacion:
            try:
                presentacion.Close()
            except Exception:
                pass
        
        # 2. Comprobación inteligente de cierre
        if powerpoint:
            try:
                # Si no quedan más presentaciones abiertas en PowerPoint, cerramos la app por completo
                if powerpoint.Presentations.Count == 0:
                    powerpoint.Quit()
            except Exception:
                # Por si acaso la instancia ya se había cerrado externamente
                pass

        presentacion = None
        powerpoint = None
        pythoncom.CoUninitialize()


def convertir_excel_a_pdf(ruta_xlsx: str) -> str:
    """
    Convierte una hoja de cálculo Excel a PDF ajustando el contenido 
    automáticamente para que quepa en la página (sin cortar columnas).
    """
    try:
        import win32com.client
        import pythoncom
    except ImportError:
        raise RuntimeError("pywin32 no está instalado. Ejecuta: pip install pywin32")

    ruta_absoluta = os.path.abspath(ruta_xlsx)
    ruta_pdf = str(Path(ruta_absoluta).with_suffix(".pdf"))

    if not os.path.exists(ruta_absoluta):
        raise FileNotFoundError(f"Archivo Excel no encontrado: {ruta_absoluta}")

    pythoncom.CoInitialize()
    excel = None
    libro = None

    try:
        logger.info("Iniciando conversión de Excel con auto-ajuste: %s", ruta_absoluta)
        excel = win32com.client.DispatchEx("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        
        libro = excel.Workbooks.Open(ruta_absoluta, ReadOnly=True)
        
        # --- Configuración de Ajuste de Página ---
        # Recorremos cada hoja del libro para aplicar el ajuste de escala
        for hoja in libro.Worksheets:
            # Activamos el modo de ajuste por número de páginas (en lugar de porcentaje)
            hoja.PageSetup.Zoom = False
            # Fuerza a que todo el ancho de las columnas quepa en 1 página de ancho
            hoja.PageSetup.FitToPagesWide = 1
            # Dejamos en False el alto para que si tiene muchas filas, continúe en la página siguiente 
            # de forma natural hacia abajo, pero sin dividirse hacia los lados.
            hoja.PageSetup.FitToPagesTall = False
        # ------------------------------------------

        # 0 = Tipo de formato PDF en Excel
        libro.ExportAsFixedFormat(0, ruta_pdf, Quality=0, IncludeDocProperties=True, IgnorePrintAreas=False)
        return ruta_pdf

    except Exception as e:
        logger.error("Error en la conversión de Excel: %s", e)
        raise RuntimeError(f"Fallo al procesar el Excel:\n{e}")

    finally:
        if libro:
            try:
                libro.Close(SaveChanges=False)
            except Exception:
                pass
        if excel:
            try:
                excel.Quit()
            except Exception:
                pass
        libro = None
        excel = None
        pythoncom.CoUninitialize()


def convertir_a_pdf(ruta_archivo: str) -> str:
    """
    Enrutador principal. Detecta formato y aplica el método óptimo para cada uno.
    """
    extension = Path(ruta_archivo).suffix.lower()

    if extension in [".pptx", ".ppt"]:
        return convertir_pptx_a_pdf(ruta_archivo)
    elif extension in [".xlsx", ".xls"]:
        return convertir_excel_a_pdf(ruta_archivo)
    else:
        raise ValueError(f"Extensión de archivo no soportada: {extension}")