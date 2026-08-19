"""
utils/filtros.py
----------------
Lógica de filtros territoriales (Asturias / León).
Centraliza lógica que antes estaba duplicada y con bugs en:
  - dialogo_catalogo_bd.py   ("AS" in string → falsos positivos)
  - productos_tab.py         ("AS" in filtros_db → falsos positivos)
  - pintar_grid_productos.py (inline)

El problema del bug: "AS" in "PASCUAL" devuelve True.
La solución usa word boundary (\b) para buscar la palabra completa.
"""

import re


# ---------------------------------------------------------------------------
# Códigos de filtro reconocidos
# ---------------------------------------------------------------------------

CODIGO_ASTURIAS = "AS"
CODIGO_LEON     = "LE"


# ---------------------------------------------------------------------------
# Detección
# ---------------------------------------------------------------------------

def tiene_filtro(filtros_str: str | None, codigo: str) -> bool:
    """
    Comprueba si `codigo` aparece como palabra completa en `filtros_str`.
    Insensible a mayúsculas/minúsculas.

    Evita falsos positivos de la versión anterior ('AS' in 'PASCUAL').

    >>> tiene_filtro("AS, LE", "AS")
    True
    >>> tiene_filtro("PASCUAL", "AS")   # bug anterior: devolvía True
    False
    >>> tiene_filtro(None, "AS")
    False
    >>> tiene_filtro("LE", "AS")
    False
    """
    if not filtros_str:
        return False
    patron = rf'\b{re.escape(codigo.upper())}\b'
    return bool(re.search(patron, filtros_str.upper()))


# ---------------------------------------------------------------------------
# Conversión dict ↔ string
# ---------------------------------------------------------------------------

# Mapa canónico: clave interna → código en BD
_MAPA_FILTROS = {
    "asturias": CODIGO_ASTURIAS,
    "leon":     CODIGO_LEON,
}


def filtros_a_dict(filtros_str: str | None) -> dict:
    """
    Convierte el string de filtros de la BD a un dict de booleanos.

    >>> filtros_a_dict("AS, LE")
    {'asturias': True, 'leon': True}
    >>> filtros_a_dict("AS")
    {'asturias': True, 'leon': False}
    >>> filtros_a_dict(None)
    {'asturias': False, 'leon': False}
    """
    return {
        clave: tiene_filtro(filtros_str, codigo)
        for clave, codigo in _MAPA_FILTROS.items()
    }


def dict_a_filtros(filtros_dict: dict) -> str:
    """
    Convierte un dict de booleanos al string de filtros para guardar en BD.

    >>> dict_a_filtros({"asturias": True, "leon": False})
    'AS'
    >>> dict_a_filtros({"asturias": True, "leon": True})
    'AS, LE'
    >>> dict_a_filtros({"asturias": False, "leon": False})
    ''
    """
    codigos = [
        codigo
        for clave, codigo in _MAPA_FILTROS.items()
        if filtros_dict.get(clave, False)
    ]
    return ", ".join(codigos)


# ---------------------------------------------------------------------------
# Filtrado de listas de productos
# ---------------------------------------------------------------------------

def filtrar_por_territorio(productos: list, asturias: bool, leon: bool) -> list:
    """
    Filtra una lista de productos según los filtros territoriales activos.
    Si ninguno está activo, devuelve la lista sin cambios.

    Reemplaza el bloque inline de dialogo_catalogo_bd.py.
    """
    if not asturias and not leon:
        return productos

    resultado = []
    for p in productos:
        filtros_str = str(p.get("filtros", "") or "")
        if (asturias and tiene_filtro(filtros_str, CODIGO_ASTURIAS)) or \
           (leon     and tiene_filtro(filtros_str, CODIGO_LEON)):
            resultado.append(p)
    return resultado