"""
ui/ventana_principal.py
-----------------------
Ventana principal de gestión (pestaña Ficheros).

Cambios respecto a la versión anterior:
  - Todas las tabs guardadas en self.tab_* (consistencia)
  - Emojis en todas las pestañas (antes solo en Productos)
  - Layout con setLayout explícito
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTabWidget

from scripts_PyQt6.ui.familias_tab_bd import FamiliasTab
from scripts_PyQt6.ui.proveedores_tab import ProveedoresTab
from scripts_PyQt6.ui.denominaciones_tab import DenominacionesTab
from scripts_PyQt6.ui.hoja_tab_bd import HojasTab
from scripts_PyQt6.ui.productos_tab_bd import ProductosTab
from scripts_PyQt6.ui.actualizar_precios_tab import ActualizarPreciosTab



class VentanaPrincipal(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session

        layout = QVBoxLayout(self)

        self.tabs = QTabWidget()

        self.tab_productos      = ProductosTab(self.session)
        self.tab_familias       = FamiliasTab(self.session)
        self.tab_proveedores    = ProveedoresTab(self.session)
        self.tab_denominaciones = DenominacionesTab(self.session)
        self.tab_hojas          = HojasTab(self.session)
        self.tab_precios        = ActualizarPreciosTab(self.session)
        

        self.tabs.addTab(self.tab_productos,      "📦 Productos")
        self.tabs.addTab(self.tab_familias,       "🏷️ Familias")
        self.tabs.addTab(self.tab_proveedores,    "🏢 Proveedores")
        self.tabs.addTab(self.tab_denominaciones, "🌍 Denominaciones")
        self.tabs.addTab(self.tab_hojas,          "📋 Hojas")
        self.tabs.addTab(self.tab_precios,        "💰 Actualizar Precios")
        

        layout.addWidget(self.tabs)