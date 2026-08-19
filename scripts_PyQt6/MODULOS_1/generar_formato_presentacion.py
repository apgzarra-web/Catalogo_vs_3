

 # Crear presentación en formato vertical
from pptx import Presentation
from pptx.util import Inches, Pt

def generar_powerpoint_vertical():
    prs = Presentation()
    
    # Cambiar a orientación vertical (portrait)
    prs.slide_width = Inches(7.5)   # Ancho reducido
    prs.slide_height = Inches(10)   # Alto aumentado
    
    print("📐 Formato: VERTICAL (Portrait) - 7.5\" x 10\"")

    return prs