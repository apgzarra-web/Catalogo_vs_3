def obtener_proveedor_producto(prod):
    for clave in ("PROVEEDOR", "Proveedor", "proveedor", "proveedor_id"):
        if clave in prod and prod[clave] not in ("", None):
            return normalizar_id(prod[clave])
    return ""

def normalizar_id(valor):
    if valor is None:
        return ""
    s = str(valor).strip()
    # Convertir 60741.0 → 60741
    if s.endswith(".0"):
        s = s[:-2]
    return s
