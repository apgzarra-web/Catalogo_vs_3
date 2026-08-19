"""
bd/precio_repo.py
-----------------
Logica de comparacion y actualizacion de precios y precio_compra en BD.
"""

import logging
from dataclasses import dataclass

from scripts_PyQt6.models import Producto
from scripts_PyQt6.bd.base_repo import BaseRepo

logger = logging.getLogger(__name__)

TOLERANCIA = 0.001


@dataclass
class CambioPrecio:
    codigo:         str
    descripcion:    str
    precio_actual:  float
    precio_nuevo:   float
    precio_compra_actual: float | None
    precio_compra_nuevo:  float | None

    @property
    def diferencia(self) -> float:
        return self.precio_nuevo - self.precio_actual

    @property
    def hay_cambio(self) -> bool:
        cambio_venta = abs(self.diferencia) > TOLERANCIA
        cambio_compra = (
            self.precio_compra_nuevo is not None and
            abs((self.precio_compra_nuevo or 0) - (self.precio_compra_actual or 0)) > TOLERANCIA
        )
        return cambio_venta or cambio_compra


class PrecioRepo(BaseRepo):

    def calcular_cambios(self, precios_excel: list[dict]) -> tuple[list[CambioPrecio], int, int]:
        cambios    = []
        sin_cambio = 0
        no_en_bd   = 0

        for item in precios_excel:
            codigo       = item["codigo"]
            precio_nuevo = item["precio"]
            pme_nuevo    = item.get("precio_compra")

            try:
                producto = self.session.query(Producto).filter_by(
                    codigo=int(codigo)).first()
            except (ValueError, TypeError):
                no_en_bd += 1
                continue

            if producto is None:
                no_en_bd += 1
                continue

            cambio = CambioPrecio(
                codigo               = codigo,
                descripcion          = producto.nombre or "",
                precio_actual        = producto.precio or 0.0,
                precio_nuevo         = precio_nuevo,
                precio_compra_actual = producto.precio_compra,
                precio_compra_nuevo  = pme_nuevo,
            )

            if cambio.hay_cambio:
                cambios.append(cambio)
            else:
                sin_cambio += 1

        logger.info("Cambios: %d con cambio, %d sin cambio, %d no en BD",
                    len(cambios), sin_cambio, no_en_bd)
        return cambios, sin_cambio, no_en_bd

    def aplicar_cambios(self, cambios: list[CambioPrecio]) -> int:
        actualizados = 0
        for cambio in cambios:
            try:
                producto = self.session.query(Producto).filter_by(
                    codigo=int(cambio.codigo)).first()
                if producto:
                    producto.precio = cambio.precio_nuevo
                    if cambio.precio_compra_nuevo is not None:
                        producto.precio_compra = cambio.precio_compra_nuevo
                    actualizados += 1
            except (ValueError, TypeError) as e:
                logger.warning("Error actualizando %s: %s", cambio.codigo, e)

        if actualizados > 0:
            self._commit_seguro()

        logger.info("Precios actualizados: %d productos", actualizados)
        return actualizados
