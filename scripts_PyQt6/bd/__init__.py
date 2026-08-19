"""
scripts_PyQt6/bd/
-----------------
Repositorios de acceso a datos. Desacoplan la UI de session.query() directo.

Importaciones disponibles:
    from scripts_PyQt6.bd.proveedor_repo    import ProveedorRepo
    from scripts_PyQt6.bd.familia_repo      import FamiliaRepo
    from scripts_PyQt6.bd.producto_repo     import ProductoRepo
    from scripts_PyQt6.bd.hoja_repo         import HojaRepo
    from scripts_PyQt6.bd.denominacion_repo import DenominacionRepo

Uso típico en un tab:
    class FamiliasTab(QWidget):
        def __init__(self, session):
            self.repo = FamiliaRepo(session)

        def cargar_datos(self):
            self.familias = self.repo.como_dict()
"""