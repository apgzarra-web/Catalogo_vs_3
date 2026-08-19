"""
ui/dialogo_proveedor.py
-----------------------
Diálogo para añadir y editar Proveedores.
Hereda de DialogoBase — solo implementa los campos específicos.


  - Hereda de DialogoBase (botones, layout y validación centralizados)
  - cargar_datos carga el campo logo correctamente
  - parent se pasa correctamente a super().__init__
"""

from PyQt6.QtWidgets import QLineEdit, QMessageBox

from .dialogo_base import DialogoBase
#from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_PROVEEDORES
from scripts_PyQt6.config_rutas_ZARRA import CARPETA_LOGOS_PROVEEDORES


class DialogoProveedor(DialogoBase):
    def __init__(self, parent=None):
        super().__init__("Ficha de Proveedor", parent)
        self._construir_campos()

    # ------------------------------------------------------------------
    # Construcción de campos
    # ------------------------------------------------------------------

    def _construir_campos(self):
        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Ej: 60741")
        self.form.addRow("Código *:", self.input_codigo)

        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Nombre de la empresa")
        self.form.addRow("Nombre *:", self.input_nombre)

        self.input_web = QLineEdit()
        self.input_web.setPlaceholderText("https://www.ejemplo.com")
        self.form.addRow("Web:", self.input_web)

        self.input_tagline = QLineEdit()
        self.input_tagline.setPlaceholderText("Eslogan o frase corta")
        self.form.addRow("Tagline:", self.input_tagline)

        self.input_logo = self._añadir_campo_logo("Logo:", CARPETA_LOGOS_PROVEEDORES)

    # ------------------------------------------------------------------
    # Validación
    # ------------------------------------------------------------------

    def validar_y_guardar(self):
        if not self.input_codigo.text().strip():
            QMessageBox.warning(self, "Campo obligatorio", "El Código es obligatorio.")
            return
        if not self.input_nombre.text().strip():
            QMessageBox.warning(self, "Campo obligatorio", "El Nombre es obligatorio.")
            return
        self.accept()

    # ------------------------------------------------------------------
    # Carga y obtención de datos
    # ------------------------------------------------------------------

    def cargar_datos(self, datos: dict):
        self.input_codigo.setText(str(datos.get("codigo", "")))
        self.input_codigo.setEnabled(False)  # PK no editable
        self.input_nombre.setText(datos.get("nombre", "") or "")
        self.input_web.setText(datos.get("web", "") or "")
        self.input_tagline.setText(datos.get("tagline", "") or "")
        self.input_logo.setText(datos.get("logo", "") or "")

    def obtener_datos(self) -> dict:
        return {
            "codigo":  self.input_codigo.text().strip(),
            "nombre":  self.input_nombre.text().strip(),
            "web":     self.input_web.text().strip(),
            "tagline": self.input_tagline.text().strip(),
            "logo":    self.input_logo.text().strip(),
        }