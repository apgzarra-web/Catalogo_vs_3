"""
utils/texto.py
--------------
Helpers de limpieza y manipulación de strings.
Centraliza lógica que antes estaba duplicada en:
  - agrupar_productos_sin_imagen.py  (_clean)
  - pintar_grid_productos.py         (_get_str)
"""

import textwrap


# ---------------------------------------------------------------------------
# Limpieza básica
# ---------------------------------------------------------------------------

def limpiar(valor, default: str = "") -> str:
    """
    Convierte cualquier valor a string limpio.
    Devuelve `default` si el valor es None, vacío o la cadena 'nan'.

    >>> limpiar(None)
    ''
    >>> limpiar("  nan  ")
    ''
    >>> limpiar(42)
    '42'
    """
    if valor is None:
        return default
    s = str(valor).strip()
    return default if s.lower() == "nan" else s


def obtener_str(prod: dict, *claves, default: str = "") -> str:
    """
    Devuelve el primer valor limpio encontrado en `prod` para las claves dadas.
    Útil para dicts con claves en distintos formatos (ej: 'codigo' vs 'CODIGO').

    >>> obtener_str({"codigo": "ABC"}, "codigo", "CODIGO")
    'ABC'
    >>> obtener_str({"CODIGO": "XYZ"}, "codigo", "CODIGO")
    'XYZ'
    >>> obtener_str({}, "codigo", default="SIN CÓDIGO")
    'SIN CÓDIGO'
    """
    for clave in claves:
        if clave in prod and prod[clave]:
            resultado = limpiar(prod[clave])
            if resultado:
                return resultado
    return default


# ---------------------------------------------------------------------------
# Truncado
# ---------------------------------------------------------------------------

def truncar(texto: str, max_chars: int, sufijo: str = "…") -> str:
    """
    Trunca `texto` a `max_chars` caracteres añadiendo `sufijo` si se cortó.

    >>> truncar("Texto muy largo", 10)
    'Texto muy…'
    >>> truncar("Corto", 10)
    'Corto'
    """
    if len(texto) <= max_chars:
        return texto
    return texto[:max_chars] + sufijo


def partir_en_lineas(texto: str, max_chars_linea: int = 30, max_lineas: int = 2) -> str:
    """
    Divide `texto` en un máximo de `max_lineas` líneas de `max_chars_linea`
    caracteres cada una. Si el texto no cabe, la última línea lleva '…'.

    Reemplaza el bucle manual de palabras de pintar_grid_productos.py.

    >>> partir_en_lineas("Palabra uno dos tres cuatro cinco", 15, 2)
    'Palabra uno dos\\ntres cuatro…'
    """
    todas_las_lineas = textwrap.wrap(texto, width=max_chars_linea)
    lineas = todas_las_lineas[:max_lineas]

    if not lineas:
        return ""

    # Si textwrap generó más líneas de las que mostramos, hay texto cortado
    se_corto = len(todas_las_lineas) > max_lineas
    if se_corto:
        ultima = lineas[-1]
        if len(ultima) < max_chars_linea:
            lineas[-1] = ultima + "…"
        else:
            lineas[-1] = ultima[:max_chars_linea - 1] + "…"

    return "\n".join(lineas)