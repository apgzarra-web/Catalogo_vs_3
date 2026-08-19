"""
bd/hoja_repo.py
---------------
Repositorio para la tabla 'hojas'.
Desacopla hojas_tab.py de session.query() directo.
"""

from scripts_PyQt6.models import Hoja
from .base_repo import BaseRepo


class HojaRepo(BaseRepo):

    def todos(self) -> list[Hoja]:
        """Devuelve todas las hojas ordenadas por orden."""
        return self.session.query(Hoja).order_by(Hoja.orden).all()

    def por_id(self, id_hoja: int) -> Hoja | None:
        """Devuelve una hoja por su id, o None si no existe."""
        return self.session.query(Hoja).filter_by(id=id_hoja).first()

    def añadir(self, hoja: Hoja) -> None:
        """Añade una nueva hoja y hace commit."""
        self.session.add(hoja)
        self._commit_seguro()

    def guardar(self) -> None:
        """Persiste cambios sobre una hoja ya modificada."""
        self._commit_seguro()

    def eliminar(self, hoja: Hoja) -> None:
        """Elimina una hoja y hace commit."""
        self.session.delete(hoja)
        self._commit_seguro()