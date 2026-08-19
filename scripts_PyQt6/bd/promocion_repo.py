"""
bd/promocion_repo.py
Repositorio para Promocion y PromocionLinea.
"""

import logging
from scripts_PyQt6.models import Promocion, PromocionLinea
from .base_repo import BaseRepo

logger = logging.getLogger(__name__)


class PromocionRepo(BaseRepo):

    def todas(self):
        return self.session.query(Promocion).order_by(Promocion.id.desc()).all()

    def por_id(self, id_promo):
        return self.session.query(Promocion).filter_by(id=id_promo).first()

    def aniadir(self, promocion):
        self.session.add(promocion)
        self._commit_seguro()

    def guardar(self):
        self._commit_seguro()

    def eliminar(self, promocion):
        self.session.delete(promocion)
        self._commit_seguro()

    def aniadir_linea(self, linea):
        self.session.add(linea)
        self._commit_seguro()

    def eliminar_linea(self, linea):
        self.session.delete(linea)
        self._commit_seguro()

    def linea_por_id(self, id_linea):
        return self.session.query(PromocionLinea).filter_by(id=id_linea).first()

    def producto_ya_en_promocion(self, promocion_id, producto_id):
        return self.session.query(PromocionLinea).filter_by(
            promocion_id=promocion_id,
            producto_id=producto_id
        ).first() is not None