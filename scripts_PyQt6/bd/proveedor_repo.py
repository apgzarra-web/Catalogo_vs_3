"""
bd/proveedor_repo.py
--------------------
Repositorio para la tabla 'proveedores'.
Desacopla proveedores_tab.py de session.query() directo.
"""

from scripts_PyQt6.models import Proveedor
from .base_repo import BaseRepo


class ProveedorRepo(BaseRepo):

    def todos(self) -> list[Proveedor]:
        """Devuelve todos los proveedores ordenados por nombre."""
        return self.session.query(Proveedor).order_by(Proveedor.nombre).all()

    def por_codigo(self, codigo: int) -> Proveedor | None:
        """Devuelve un proveedor por su código, o None si no existe."""
        return self.session.query(Proveedor).filter_by(codigo=codigo).first()

    def como_dict(self) -> dict[str, dict]:
        """
        Devuelve un dict {str(codigo): {"nombre": ..., "logo": ...}}
        listo para pasar al generador de catálogo.
        """
        return {
            str(p.codigo): {"nombre": p.nombre, "logo": p.logo or ""}
            for p in self.todos()
        }

    def añadir(self, proveedor: Proveedor) -> None:
        """Añade un nuevo proveedor y hace commit."""
        self.session.add(proveedor)
        self._commit_seguro()

    def guardar(self) -> None:
        """Persiste cambios sobre un proveedor ya modificado."""
        self._commit_seguro()

    def eliminar(self, proveedor: Proveedor) -> None:
        """Elimina un proveedor y hace commit."""
        self.session.delete(proveedor)
        self._commit_seguro()