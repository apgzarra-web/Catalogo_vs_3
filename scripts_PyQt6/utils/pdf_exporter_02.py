"""
utils/pdf_exporter.py
---------------------
Conversión de PPTX a PDF usando PowerPoint (Office 365) via win32com.

Requisitos:
  - Microsoft PowerPoint instalado (Office 365)
  - pywin32 instalado (pip install pywin32)

La conversión la realiza el propio PowerPoint en segundo plano,
sin abrir ninguna ventana visible.
"""

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


def convertir_a_pdf(ruta_pptx: str) -> str:
    """
    Convierte un archivo PPTX a PDF usando PowerPoint.

    Devuelve la ruta del PDF generado.
    Lanza RuntimeError si la conversión falla.

    El PDF se guarda en la misma carpeta que el PPTX,
    con el mismo nombre pero extensión .pdf.
    """
    try:
        import win32com.client
    except ImportError:
        raise RuntimeError("pywin32 no está instalado. Ejecuta: pip install pywin32")

    ruta_pptx = str(Path(ruta_pptx).resolve())
    ruta_pdf  = str(Path(ruta_pptx).with_suffix(".pdf").resolve())

    if not os.path.exists(ruta_pptx):
        raise FileNotFoundError(f"Archivo PPTX no encontrado: {ruta_pptx}")

    powerpoint = None
    presentacion = None

    try:
        logger.info("Abriendo PowerPoint para convertir: %s", ruta_pptx)
        powerpoint = win32com.client.Dispatch("PowerPoint.Application")
        powerpoint.Visible = True   # Office 365 no permite Visible=False
        powerpoint.WindowState = 2  # 2 = ppWindowMinimized — minimizado, no molesta

        presentacion = powerpoint.Presentations.Open(
            ruta_pptx,
            ReadOnly=True,
            Untitled=False,
            WithWindow=False
        )

        # 32 = ppSaveAsPDF
        presentacion.SaveAs(ruta_pdf, 32)
        logger.info("PDF generado correctamente: %s", ruta_pdf)
        return ruta_pdf

    except Exception as e:
        logger.error("Error convirtiendo a PDF: %s", e)
        raise RuntimeError(f"No se pudo convertir a PDF:\n{e}")

    finally:
        # Siempre cerrar PowerPoint aunque falle
        if presentacion:
            try:
                presentacion.Close()
            except Exception:
                pass
        if powerpoint:
            try:
                powerpoint.Quit()
            except Exception:
                pass