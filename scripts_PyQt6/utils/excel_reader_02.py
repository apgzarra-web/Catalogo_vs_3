"""
utils/excel_reader.py
---------------------
Lectura y parseo del Excel de precios exportado del ERP.

Responsabilidades:
  - Localizar columnas 'Referencia' y 'PVP 1' por nombre (no por posición)
  - Limpiar valores numéricos con coma decimal y puntos de miles
  - Devolver lista de dicts {codigo, precio} lista para comparar con BD
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Nombres de columna esperados en el Excel del ERP
COL_CODIGO = "Referencia"
COL_PRECIO = "PVP 1"


def leer_precios_excel(ruta: str) -> list[dict]:
    """
    Lee el Excel del ERP y devuelve una lista de dicts:
        [{"codigo": "1013", "precio": 1.10}, ...]

    - Busca las columnas por nombre, no por posición
    - Ignora filas con precio 0 o no convertible
    - Ignora filas sin código válido

    Lanza ValueError si no encuentra las columnas esperadas.
    Lanza FileNotFoundError si el archivo no existe.
    """
    try:
        import openpyxl
    except ImportError:
        raise ImportError("openpyxl no está instalado. Ejecuta: pip install openpyxl")

    ruta_path = Path(ruta)
    if not ruta_path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}")

    wb = openpyxl.load_workbook(ruta_path, read_only=True, data_only=True)
    ws = wb.active

    # Leer cabecera
    cabecera = [str(cell.value).strip() if cell.value else "" for cell in next(ws.iter_rows(min_row=1, max_row=1))]

    # Localizar columnas por nombre
    try:
        idx_codigo = cabecera.index(COL_CODIGO)
    except ValueError:
        raise ValueError(f"Columna '{COL_CODIGO}' no encontrada. Columnas disponibles: {cabecera}")

    try:
        idx_precio = cabecera.index(COL_PRECIO)
    except ValueError:
        raise ValueError(f"Columna '{COL_PRECIO}' no encontrada. Columnas disponibles: {cabecera}")

    logger.info("Columna '%s' en posición %d, '%s' en posición %d",
                COL_CODIGO, idx_codigo, COL_PRECIO, idx_precio)

    resultado = []
    filas_ignoradas = 0

    for fila in ws.iter_rows(min_row=2, values_only=True):
        codigo = fila[idx_codigo]
        precio_raw = fila[idx_precio]

        # Validar código
        if codigo is None or str(codigo).strip() == "":
            filas_ignoradas += 1
            continue

        codigo_str = str(int(codigo)) if isinstance(codigo, float) else str(codigo).strip()

        # Convertir precio
        precio = _convertir_precio(precio_raw)
        if precio is None or precio == 0.0:
            filas_ignoradas += 1
            continue

        resultado.append({"codigo": codigo_str, "precio": precio})

    wb.close()

    logger.info("Excel leído: %d precios válidos, %d filas ignoradas", len(resultado), filas_ignoradas)
    return resultado


def _convertir_precio(valor) -> float | None:
    """
    Convierte un valor de celda Excel a float.
    Acepta: float, int, string con coma decimal ('1,10'), puntos de miles ('1.996,00').
    Devuelve None si no es convertible.
    """
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    try:
        # String con formato europeo: '1.996,00' → '1996.00'
        s = str(valor).strip().replace(".", "").replace(",", ".")
        return float(s)
    except (ValueError, TypeError):
        return None