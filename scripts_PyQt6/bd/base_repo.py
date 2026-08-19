"""
bd/base_repo.py
---------------
Clase base para todos los repositorios.
Centraliza la lógica de commit/rollback que antes estaba
duplicada (y a veces incompleta) en cada tab de la UI.
"""

import logging
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class BaseRepo:
    """
    Repositorio base. Todos los repos heredan de aquí.
    Proporciona _commit_seguro() para evitar sesiones sucias.
    """

    def __init__(self, session: Session):
        self.session = session

    def _commit_seguro(self) -> bool:
        """
        Intenta hacer commit. Si falla, hace rollback y loguea el error.
        Devuelve True si tuvo éxito, False si falló.

        Reemplaza el patrón repetido en cada tab:
            try:
                self.session.commit()
            except Exception as e:
                self.session.rollback()
                QMessageBox.critical(...)
        
        La UI sigue siendo responsable de mostrar el error al usuario
        usando el valor de retorno o capturando la excepción.
        """
        try:
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            logger.error("Error en commit: %s", e)
            raise  # re-lanzamos para que la UI pueda mostrar el mensaje