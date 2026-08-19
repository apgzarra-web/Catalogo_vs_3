"""
utils/calculos_promo.py
Calculos de precios promocionales.
"""


def calcular_precio_nuevo(tipo, precio_tarifa,
                           uds_compra=None, uds_regalo=None,
                           descuento_pct=None, precio_fijo=None):
    if not precio_tarifa:
        return None
    if tipo == "unidades" and uds_compra and uds_regalo:
        return round(precio_tarifa * uds_compra / (uds_compra + uds_regalo), 2)
    if tipo == "descuento" and descuento_pct is not None:
        return round(precio_tarifa * (1 - descuento_pct / 100), 2)
    if tipo == "precio_fijo" and precio_fijo is not None:
        return round(precio_fijo, 2)
    return None


def descripcion_promo(tipo, uds_compra=None, uds_regalo=None, descuento_pct=None):
    if tipo == "unidades":
        return f"{uds_compra} + {uds_regalo}"
    if tipo == "descuento":
        pct = int(descuento_pct) if descuento_pct == int(descuento_pct) else descuento_pct
        return f"-{pct}%"
    if tipo == "precio_fijo":
        return "PRECIO ESPECIAL"
    return ""