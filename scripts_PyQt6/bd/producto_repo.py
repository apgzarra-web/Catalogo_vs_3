"""
bd/producto_repo.py
-------------------
Repositorio para la tabla 'productos'.
Desacopla productos_tab.py y catalogo_tab.py de session.query() directo.
"""

from scripts_PyQt6.models import Producto
from .base_repo import BaseRepo


class ProductoRepo(BaseRepo):

    def todos(self) -> list[Producto]:
        """Devuelve todos los productos ordenados por nombre."""
        return self.session.query(Producto).order_by(Producto.nombre).all()

    def por_codigo(self, codigo: int) -> Producto | None:
        """Devuelve un producto por su código, o None si no existe."""
        return self.session.query(Producto).filter_by(codigo=codigo).first()

    def por_proveedor(self, proveedor_id: int) -> list[Producto]:
        """Devuelve todos los productos de un proveedor."""
        return self.session.query(Producto).filter_by(
            proveedor_id=proveedor_id
        ).order_by(Producto.nombre).all()

    def como_lista_dicts(self) -> list[dict]:
        """
        Devuelve todos los productos como lista de dicts.
        Formato listo para pasar al DialogoCatalogo.
        Reemplaza el bucle de conversión en catalogo_tab.py.
        """
        return [
            {
                "codigo":       str(p.codigo),
                "descripcion":  p.nombre,
                "proveedor_id": str(p.proveedor_id),
                "familia_id":   str(p.familia_id),
                "precio":       p.precio,
                "filtros":      p.filtros or "",
                "promocion":    p.promocion,
                "sin_cargo":    p.sin_cargo,
                "metadata_url": p.metadata_url or "",
                "hoja":         p.hoja or "SIN ASIGNAR",
            }
            for p in self.todos()
        ]

    def guardar(self) -> None:
        """Persiste cambios sobre un producto ya modificado."""
        self._commit_seguro()