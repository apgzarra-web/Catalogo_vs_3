"""
main.py
-------
Punto de entrada de la aplicación.

Cambios respecto a la versión anterior:
  - engine guardado en self.engine y dispose() en closeEvent
  - try/except en conexión BD con mensaje amigable
  - Lógica de BD extraída a _crear_sesion_db()
  - Importaciones de modelos sin uso directo eliminadas
  - tabs guardado en self.tabs para consistencia
  - Comentarios de sección excesivos eliminados
"""

import sys
import logging

from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget, QMessageBox

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from scripts_PyQt6.models import Base
from scripts_PyQt6.ui.catalogo_tab_bd import CatalogoTab
from scripts_PyQt6.ui.ventana_principal_bd import VentanaPrincipal
from scripts_PyQt6.ui.promociones_tab import PromocionesTab
from scripts_PyQt6.ui.tarifa_tab import TarifaTab
#from scripts_PyQt6.config_rutas_APG import ruta_db
from scripts_PyQt6.config_rutas_ZARRA import ruta_db

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger(__name__)


def _crear_sesion_db(ruta: str):
    """Crea el engine y la sesión SQLAlchemy. Lanza excepción si falla."""
    engine = create_engine(f"sqlite:///{ruta}")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return engine, Session()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Catálogo Industrial Zarracina - Base de Datos Activa")
        self.resize(1200, 850)

        try:
            self.engine, self.session = _crear_sesion_db(ruta_db)
        except Exception as e:
            QMessageBox.critical(None, "Error de base de datos",
                                 f"No se pudo conectar a la base de datos:\n{e}")
            sys.exit(1)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.tab_catalogo    = CatalogoTab(self.session)
        self.tab_ficheros    = VentanaPrincipal(self.session)
        self.tab_promociones = PromocionesTab(self.session)
        self.tab_tarifa      = TarifaTab(self.session)

        self.tabs.addTab(self.tab_catalogo,    "Catalogo")
        self.tabs.addTab(self.tab_ficheros,    "Ficheros")
        self.tabs.addTab(self.tab_promociones, "Promociones")
        self.tabs.addTab(self.tab_tarifa,      "Tarifa")

    def closeEvent(self, event):
        self.session.close()
        self.engine.dispose()
        event.accept()


def main():
    app = QApplication(sys.argv)
    ventana = MainWindow()
    ventana.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()