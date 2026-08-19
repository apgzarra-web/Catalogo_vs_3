"""
utils/formato.py
----------------
Helpers de conversión numérica y formato monetario.
Centraliza lógica que antes estaba duplicada en:
  - pintar_grid_productos.py  (_get_float)
  - dibujar_tabla_sin_imagen.py (_fmt_eur, _get_float inline)
"""


# ---------------------------------------------------------------------------
# Conversión numérica
# ---------------------------------------------------------------------------

def obtener_float(prod: dict, *claves) -> float | None:
    """
    Devuelve el primer valor numérico encontrado en `prod` para las claves dadas.
    Acepta strings con coma decimal ('1,50') o símbolo euro ('1.50€').
    Devuelve None si ninguna clave tiene un valor convertible.

    >>> obtener_float({"precio": "1,50"}, "precio")
    1.5
    >>> obtener_float({"precio": "1.50€"}, "precio")
    1.5
    >>> obtener_float({}, "precio") is None
    True
    """
    for clave in claves:
        if clave in prod and prod[clave] is not None:
            s = str(prod[clave]).replace(",", ".").replace("€", "").strip()
            try:
                return float(s)
            except (ValueError, TypeError):
                continue
    return None


# ---------------------------------------------------------------------------
# Formato monetario
# ---------------------------------------------------------------------------

def formatear_euro(valor, default: str = "") -> str:
    """
    Formatea un valor como precio en euros con 2 decimales.
    Acepta float, int o string (con coma o punto decimal).
    Devuelve `default` si el valor no es convertible.

    >>> formatear_euro(1.5)
    '1.50 €'
    >>> formatear_euro("1,99")
    '1.99 €'
    >>> formatear_euro(None)
    ''
    >>> formatear_euro("no es un número")
    ''
    """
    if valor is None or valor == "":
        return default
    try:
        val = float(str(valor).replace("€", "").replace(" ", "").replace(",", "."))
        return f"{val:.2f} €"
    except (ValueError, TypeError):
        return default