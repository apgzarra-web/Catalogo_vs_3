"""
bd/denominacion_repo.py
-----------------------
Repositorio para la tabla 'denominacion'.
Desacopla denominaciones_tab.py de session.query() directo.
"""

from scripts_PyQt6.models import Denominacion
from .base_repo import BaseRepo


class DenominacionRepo(BaseRepo):

    def todos(self) -> list[Denominacion]:
        """Devuelve todas las denominaciones ordenadas por nombre."""
        return self.session.query(Denominacion).order_by(Denominacion.nombre).all()

    def por_codigo(self, codigo: int) -> Denominacion | None:
        """Devuelve una denominacion por su código, o None si no existe."""
        return self.session.query(Denominacion).filter_by(codigo=codigo).first()

    def como_dict(self) -> dict[int, Denominacion]:
        """Devuelve un dict {codigo: objeto_denominacion} para lookup rápido."""
        return {d.codigo: d for d in self.todos()}

    def añadir(self, denominacion: Denominacion) -> None:
        """Añade una nueva denominacion y hace commit."""
        self.session.add(denominacion)
        self._commit_seguro()

    def guardar(self) -> None:
        """Persiste cambios sobre una denominacion ya modificada."""
        self._commit_seguro()

    def eliminar(self, denominacion: Denominacion) -> None:
        """Elimina una denominacion y hace commit."""
        self.session.delete(denominacion)
        self._commit_seguro()