import pandas as pd
import os
from math import isfinite


from scripts_PyQt6.MODULOS_1.buscar_encabezados import buscar_encabezados
from scripts_PyQt6.MODULOS_1.mapear_columnas import mapear_columnas


def _clean_token(x: object) -> str:
    """Devuelve '' si x es NaN/None/''; en caso contrario, str(x).strip()."""
    if x is None:
        return ""
    s = str(x).strip()
    if s.lower() in ("nan", "none", "null"):
        return ""
    return s


def _clean_number_token(x: object) -> str:
    """
    Normaliza tokens numéricos: 5.0 -> '5', '  6 ' -> '6'.
    Si no es número, delega en _clean_token.
    """
    s = _clean_token(x)
    if s == "":
        return ""
    # Cambia coma por punto para parseo europeo
    s2 = s.replace(",", ".")
    try:
        val = float(s2)
        # Si es entero exacto: 5.0 → 5
        
        if abs(val - int(val)) < 1e-9:
                    return str(int(val))
        return s   # devolver original si no es entero exacto (ej: '3.5')

    except:
        return s



def procesar_excel(ruta_excel):
    print("\n📊 Leyendo libro Excel…")
    xls = pd.ExcelFile(ruta_excel)

    hojas_disponibles = xls.sheet_names
    print(f"📋 Hojas detectadas: {hojas_disponibles}")

    productos_por_hoja = {}

    for hoja in hojas_disponibles:
        print(f"\n🔎 Procesando hoja: '{hoja}'...")

        try:
            df = pd.read_excel(ruta_excel, sheet_name=hoja)
        except Exception as e:
            print(f"   ❌ Error leyendo la hoja '{hoja}': {e}")
            continue

        # Buscar encabezados válidos
        df_procesado, fila_encabezados = buscar_encabezados(df)

        if fila_encabezados == -1:
            print(f"   ⚠️ Hoja '{hoja}' ignorada: no tiene encabezados válidos.")
            continue

        print(f"   ✔ Encabezados detectados en fila {fila_encabezados}")
        print(f"   📌 Columnas: {list(df_procesado.columns)}")

        # Mapear columnas
        mapeo = mapear_columnas(df_procesado.columns)

        if 'codigo' not in mapeo or 'descripcion' not in mapeo:
            print(f"   ❌ Hoja '{hoja}' ignorada: faltan columnas esenciales.")
            continue

        # =======================
        #  PROCESAR PRODUCTOS
        # =======================
        productos = []

        for idx, fila in df_procesado.iterrows():
            codigo = fila.get(mapeo['codigo'])
            descripcion = fila.get(mapeo['descripcion'])

            if pd.isna(codigo) or pd.isna(descripcion) or codigo == '' or descripcion == '':
                continue

            # Normalizar código
            codigo_str = str(int(float(codigo))) if str(codigo).replace('.', '').isdigit() else str(codigo)

            # PROMOS (dejamos tu lógica intacta)
            promo_1 = _clean_number_token(fila.get("PROMO", ""))
            promo_2 = _clean_token(fila.get('SIGNO', ''))
            promo_3 = _clean_number_token(fila.get('EXTRA', ''))

            if (promo_1 == "" and promo_3 == ""):
                promo = ""
            elif promo_1 == "" and promo_3 != "":
                promo = ""
            elif promo_1 != "" and promo_3 == "" and promo_2 != "":
                promo = ""
            else:
                promo = f"{promo_1}{promo_2}{promo_3}"

            producto = {
                'codigo': codigo_str,
                'descripcion': str(descripcion),
                'precio': fila.get(mapeo.get('precio', ''), 0),
                'precio_final': fila.get(mapeo.get('precio_final', ''), 0),
                'unidades': fila.get(mapeo.get('unidades', ''), ''),
                'caja': fila.get(mapeo.get('caja', ''), ''),
                'familias': fila.get(mapeo.get('familias', ''), ''),
                'proveedor': fila.get(mapeo.get('proveedor', ''), ''),
                'promociones': promo,
                'hoja': hoja
            }
            productos.append(producto)

        productos_por_hoja[hoja] = productos
        print(f"   ✅ {len(productos)} productos válidos en '{hoja}'")

    return productos_por_hoja
    
    