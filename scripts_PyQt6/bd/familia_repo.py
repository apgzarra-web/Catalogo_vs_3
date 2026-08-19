"""
bd/familia_repo.py
------------------
Repositorio para la tabla 'familias'.
Desacopla familias_tab.py de session.query() directo.
"""

from scripts_PyQt6.models import Familia
from .base_repo import BaseRepo


class FamiliaRepo(BaseRepo):

    def todos(self) -> list[Familia]:
        """Devuelve todas las familias ordenadas por orden."""
        return self.session.query(Familia).order_by(Familia.orden).all()

    def por_codigo(self, codigo: int) -> Familia | None:
        """Devuelve una familia por su código, o None si no existe."""
        return self.session.query(Familia).filter_by(codigo=codigo).first()

    def como_dict(self) -> dict[int, Familia]:
        """Devuelve un dict {codigo: objeto_familia} para lookup rápido."""
        return {f.codigo: f for f in self.todos()}

    def como_dict_orden(self) -> dict[int, int]:
        """
        Devuelve un dict {familia_id: orden} para ordenar productos
        por familia dentro de cada hoja del catálogo.
        """
        return {f.codigo: f.orden for f in self.todos()}

    def añadir(self, familia: Familia) -> None:
        """Añade una nueva familia y hace commit."""
        self.session.add(familia)
        self._commit_seguro()

    def guardar(self) -> None:
        """Persiste cambios sobre una familia ya modificada."""
        self._commit_seguro()

    def eliminar(self, familia: Familia) -> None:
        """
        Elimina una familia, reajusta el orden del resto y hace commit.
        Reemplaza la lógica inline de familias_tab.eliminar_familia().
        """
        orden_eliminado = familia.orden
        self.session.delete(familia)

        # Reajustar órdenes de las familias posteriores
        resto = self.session.query(Familia).filter(
            Familia.orden > orden_eliminado
        ).all()
        for f in resto:
            f.orden -= 1

        self._commit_seguro()