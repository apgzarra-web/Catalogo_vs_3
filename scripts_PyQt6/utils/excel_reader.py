"""
utils/excel_reader.py
---------------------
Lectura y parseo del Excel de precios exportado del ERP.
Lee PVP 1 (precio venta) y P.M.E. (precio compra).
"""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)

COL_CODIGO = "Referencia"
COL_PRECIO = "PVP 1"
COL_PME    = "P.M.E."


def leer_precios_excel(ruta: str) -> list[dict]:
    """
    Lee el Excel del ERP y devuelve lista de dicts:
        [{"codigo": "1013", "precio": 1.10, "precio_compra": 0.81}, ...]

    precio_compra puede ser None si la columna P.M.E. no existe o el valor es 0.
    """
    try:
        import openpyxl
    except ImportError:
        raise ImportError("openpyxl no instalado. Ejecuta: pip install openpyxl")

    ruta_path = Path(ruta)
    if not ruta_path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}")

    wb = openpyxl.load_workbook(ruta_path, read_only=True, data_only=True)
    ws = wb.active

    cabecera = [
        str(cell.value).strip() if cell.value else ""
        for cell in next(ws.iter_rows(min_row=1, max_row=1))
    ]

    try:
        idx_codigo = cabecera.index(COL_CODIGO)
    except ValueError:
        raise ValueError(f"Columna '{COL_CODIGO}' no encontrada. Columnas: {cabecera}")

    try:
        idx_precio = cabecera.index(COL_PRECIO)
    except ValueError:
        raise ValueError(f"Columna '{COL_PRECIO}' no encontrada. Columnas: {cabecera}")

    # P.M.E. es opcional
    idx_pme = cabecera.index(COL_PME) if COL_PME in cabecera else None
    if idx_pme is None:
        logger.warning("Columna '%s' no encontrada — precio_compra no se importara", COL_PME)

    resultado = []
    filas_ignoradas = 0

    for fila in ws.iter_rows(min_row=2, values_only=True):
        codigo    = fila[idx_codigo]
        precio_raw = fila[idx_precio]
        pme_raw   = fila[idx_pme] if idx_pme is not None else None

        if codigo is None or str(codigo).strip() == "":
            filas_ignoradas += 1
            continue

        codigo_str = str(int(codigo)) if isinstance(codigo, float) else str(codigo).strip()

        precio = _convertir_precio(precio_raw)
        if precio is None or precio == 0.0:
            filas_ignoradas += 1
            continue

        precio_compra = _convertir_precio(pme_raw)

        resultado.append({
            "codigo":        codigo_str,
            "precio":        precio,
            "precio_compra": precio_compra,
        })

    wb.close()
    logger.info("Excel leido: %d precios validos, %d filas ignoradas",
                len(resultado), filas_ignoradas)
    return resultado


def _convertir_precio(valor) -> float | None:
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor) if float(valor) > 0 else None
    try:
        s = str(valor).strip().replace(".", "").replace(",", ".")
        v = float(s)
        return v if v > 0 else None
    except (ValueError, TypeError):
        return None
