"""
MODULOS_1/generar_tarifa_excel.py
----------------------------------
Genera la tarifa de precios en formato Excel (.xlsx).
Una pestaña por hoja del catalogo + portada.
Columnas confidenciales (P.M.E. y Margen) opcionales.
"""

import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Colores
COLOR_CABECERA_FONDO = "002060"   # azul oscuro
COLOR_CABECERA_TEXTO = "FFFFFF"   # blanco
COLOR_PROVEEDOR_FONDO = "D6E4F0"  # azul claro
COLOR_FILA_ALTERNA   = "F5F5F5"   # gris claro
COLOR_PROMO          = "E2EFDA"   # verde claro
COLOR_PORTADA_FONDO  = "002060"
COLOR_PME_FONDO      = "FFF2CC"   # amarillo claro — columnas confidenciales


def generar_tarifa_excel(productos, hojas_config, datos_proveedores,
                          ruta_salida, opciones=None):
    """
    productos: lista de dicts con campos del producto
    hojas_config: lista de objetos Hoja ordenados
    datos_proveedores: dict {str(prov_id): {"nombre": ..., "logo": ...}}
    opciones: dict con flags de configuracion
    """
    try:
        import openpyxl
        from openpyxl.styles import (
            Font, PatternFill, Alignment, Border, Side, numbers
        )
        from openpyxl.utils import get_column_letter
    except ImportError:
        raise ImportError("openpyxl no instalado. Ejecuta: pip install openpyxl")

    if opciones is None:
        opciones = {}

    incluir_pme    = opciones.get("incluir_pme", False)
    incluir_margen = opciones.get("incluir_margen", False) and incluir_pme

    wb = openpyxl.Workbook()
    wb.remove(wb.active)  # quitar hoja por defecto

    # Portada
    _crear_portada(wb, opciones)

    # Jerarquizar productos: hoja -> familia_orden -> proveedor
    jerarquia = {}
    for p in productos:
        if not p.get("precio") or p["precio"] <= 0:
            continue
        hoja = p.get("hoja", "SIN ASIGNAR")
        if hoja == "SIN ASIGNAR":
            continue
        ford  = p.get("familia_orden", 999)
        prov  = str(p.get("proveedor_id", ""))
        jerarquia.setdefault(hoja, {}).setdefault(ford, {}).setdefault(prov, []).append(p)

    # Una pestaña por hoja
    for hoja_obj in hojas_config:
        nombre_hoja = hoja_obj.nombre
        if nombre_hoja not in jerarquia:
            continue

        # Nombre de pestaña — max 31 chars, sin caracteres especiales
        nombre_tab = nombre_hoja[:31].replace("/", "-").replace("\\", "-")
        ws = wb.create_sheet(title=nombre_tab)

        _escribir_cabecera_columnas(ws, incluir_pme, incluir_margen)

        fila_actual = 2
        for ford in sorted(jerarquia[nombre_hoja].keys()):
            for prov_id, lista_prod in jerarquia[nombre_hoja][ford].items():
                nombre_prov = datos_proveedores.get(prov_id, {}).get("nombre", "DESCONOCIDO")
                fila_actual = _escribir_seccion_proveedor(
                    ws, nombre_prov, lista_prod, fila_actual,
                    incluir_pme, incluir_margen
                )
                fila_actual += 1  # fila vacía entre proveedores

        _ajustar_anchos(ws, incluir_pme, incluir_margen)
        ws.auto_filter.ref = f"A1:{get_column_letter(ws.max_column)}1"
        ws.freeze_panes = "A2"

    wb.save(ruta_salida)
    logger.info("Tarifa Excel guardada: %s", ruta_salida)


def _crear_portada(wb, opciones):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    ws = wb.create_sheet(title="Portada", index=0)
    ws.sheet_view.showGridLines = False

    mes_anio = datetime.now().strftime("%B %Y").capitalize()

    # Titulo
    ws.merge_cells("B3:F3")
    ws["B3"] = "INDUSTRIAL ZARRACINA, S.A."
    ws["B3"].font = Font(name="Calibri", size=20, bold=True, color="002060")
    ws["B3"].alignment = Alignment(horizontal="center", vertical="center")

    ws.merge_cells("B5:F5")
    ws["B5"] = "TARIFA DE PRECIOS"
    ws["B5"].font = Font(name="Calibri", size=28, bold=True, color="002060")
    ws["B5"].alignment = Alignment(horizontal="center", vertical="center")

    ws.merge_cells("B7:F7")
    ws["B7"] = mes_anio
    ws["B7"].font = Font(name="Calibri", size=16, color="555555")
    ws["B7"].alignment = Alignment(horizontal="center", vertical="center")

    ws.row_dimensions[3].height = 40
    ws.row_dimensions[5].height = 60
    ws.row_dimensions[7].height = 30

    for col in range(1, 8):
        ws.column_dimensions[get_column_letter(col)].width = 18


def _cabeceras(incluir_pme, incluir_margen):
    cols = [
        ("CODIGO",       8),
        ("DESCRIPCION",  45),
        ("UDS.CAJA",     9),
        ("PRECIO",       10),
        ("PROMO",        8),
        ("P.C/PROMO",    10),
        ("AS",           5),
        ("LE",           5),
    ]
    if incluir_pme:
        cols.append(("P.M.E.",  10))
    if incluir_margen:
        cols.append(("MARGEN%", 10))
    return cols


def _escribir_cabecera_columnas(ws, incluir_pme, incluir_margen):
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    fill_cab = PatternFill("solid", fgColor=COLOR_CABECERA_FONDO)
    fill_pme = PatternFill("solid", fgColor="7F7F7F")  # gris oscuro para PME
    font_cab = Font(name="Calibri", bold=True, color=COLOR_CABECERA_TEXTO, size=10)
    border   = Border(
        bottom=Side(style="thin", color="AAAAAA"),
        right=Side(style="thin", color="AAAAAA")
    )

    for col, (nombre, ancho) in enumerate(_cabeceras(incluir_pme, incluir_margen), 1):
        cell = ws.cell(row=1, column=col, value=nombre)
        # Columnas PME y margen en gris oscuro para indicar confidencial
        if nombre in ("P.M.E.", "MARGEN%"):
            cell.fill = fill_pme
        else:
            cell.fill = fill_cab
        cell.font      = font_cab
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border    = border

    ws.row_dimensions[1].height = 22


def _escribir_seccion_proveedor(ws, nombre_prov, productos, fila_inicio,
                                 incluir_pme, incluir_margen):
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    fill_prov  = PatternFill("solid", fgColor=COLOR_PROVEEDOR_FONDO)
    fill_alt   = PatternFill("solid", fgColor=COLOR_FILA_ALTERNA)
    fill_promo = PatternFill("solid", fgColor=COLOR_PROMO)
    fill_pme   = PatternFill("solid", fgColor=COLOR_PME_FONDO)
    border     = Border(
        bottom=Side(style="thin", color="DDDDDD"),
        right=Side(style="thin",  color="DDDDDD")
    )

    num_cols = len(_cabeceras(incluir_pme, incluir_margen))

    # Fila de proveedor
    ws.merge_cells(start_row=fila_inicio, start_column=1,
                   end_row=fila_inicio, end_column=num_cols)
    cell = ws.cell(row=fila_inicio, column=1, value=nombre_prov.upper())
    cell.font      = Font(name="Calibri", bold=True, italic=True,
                          size=11, color="002060")
    cell.fill      = fill_prov
    cell.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[fila_inicio].height = 18
    fila_actual = fila_inicio + 1

    for i, p in enumerate(productos):
        tarifa = p.get("precio", 0.0) or 0.0
        promo_txt, p_promo = _calcular_promo(p, tarifa)
        as_txt = "X" if _tiene_filtro(p.get("filtros", ""), "AS") else ""
        le_txt = "X" if _tiene_filtro(p.get("filtros", ""), "LE") else ""

        valores = [
            p.get("codigo", ""),
            p.get("descripcion", ""),
            p.get("unidades", ""),
            tarifa,
            promo_txt,
            p_promo,
            as_txt,
            le_txt,
        ]
        if incluir_pme:
            valores.append(p.get("precio_compra") or "")
        if incluir_margen:
            pmc  = p.get("precio_compra")
            base = p_promo if p_promo else tarifa
            if pmc and base and base > 0:
                margen = round((base - pmc) / base * 100, 2)
                valores.append(margen)
            else:
                valores.append("")

        fill_fila = fill_alt if i % 2 == 0 else None

        for col, valor in enumerate(valores, 1):
            cell = ws.cell(row=fila_actual, column=col, value=valor)
            cell.border = border
            cell.font   = Font(name="Calibri", size=9)

            # Color columnas PME y margen
            cab = _cabeceras(incluir_pme, incluir_margen)
            nombre_col = cab[col - 1][0] if col <= len(cab) else ""
            if nombre_col in ("P.M.E.", "MARGEN%"):
                cell.fill = fill_pme
            elif fill_fila:
                cell.fill = fill_fila

            # Alineacion
            if col in (1, 7, 8):
                cell.alignment = Alignment(horizontal="center")
            elif col in (4, 6, 9):
                cell.alignment = Alignment(horizontal="right")
                if isinstance(valor, float) and valor > 0:
                    cell.number_format = '#,##0.00 "EUR"'
            elif col == len(valores) and incluir_margen:
                cell.alignment = Alignment(horizontal="right")
                if isinstance(valor, float):
                    cell.number_format = '0.00"%"'

        ws.row_dimensions[fila_actual].height = 14
        fila_actual += 1

    return fila_actual


def _calcular_promo(p, tarifa):
    """Devuelve (texto_promo, precio_con_promo)."""
    from scripts_PyQt6.utils.calculos_promo import calcular_precio_nuevo
    promo    = p.get("promocion")
    sin_cargo = p.get("sin_cargo")

    if promo and sin_cargo:
        txt     = f"{promo} + {sin_cargo}"
        p_promo = calcular_precio_nuevo("unidades", tarifa,
                                         uds_compra=int(promo),
                                         uds_regalo=int(sin_cargo))
        return txt, p_promo
    return "", None


def _tiene_filtro(filtros_str, codigo):
    import re
    if not filtros_str:
        return False
    return bool(re.search(rf'\b{codigo}\b', filtros_str.upper()))


def _ajustar_anchos(ws, incluir_pme, incluir_margen):
    from openpyxl.utils import get_column_letter
    for col, (_, ancho) in enumerate(_cabeceras(incluir_pme, incluir_margen), 1):
        ws.column_dimensions[get_column_letter(col)].width = ancho