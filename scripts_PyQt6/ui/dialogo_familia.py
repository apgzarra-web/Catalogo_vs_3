"""
ui/dialogo_familia.py
---------------------
Diálogo para añadir y editar Familias.
Hereda de DialogoBase — solo implementa los campos específicos.
"""

from PyQt6.QtWidgets import QLineEdit, QMessageBox
from PyQt6.QtGui import QIntValidator

from .dialogo_base import DialogoBase


class DialogoFamilia(DialogoBase):
    def __init__(self, parent=None):
        super().__init__("Detalles de Familia", parent)
        self._construir_campos()

    # ------------------------------------------------------------------
    # Construcción de campos
    # ------------------------------------------------------------------

    def _construir_campos(self):
        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Ej: 100")
        self.form.addRow("Código *:", self.input_codigo)

        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Nombre de la familia")
        self.form.addRow("Nombre *:", self.input_nombre)

        self.input_desc = QLineEdit()
        self.input_desc.setPlaceholderText("Descripción opcional")
        self.form.addRow("Descripción:", self.input_desc)

        self.input_orden = QLineEdit()
        self.input_orden.setValidator(QIntValidator(0, 9999))
        self.input_orden.setPlaceholderText("Posición en el catálogo")
        self.form.addRow("Orden:", self.input_orden)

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
        self.input_nombre.setText(datos.get("nombre", ""))
        self.input_desc.setText(datos.get("descripcion", "") or "")
        self.input_orden.setText(str(datos.get("orden", "")))

    def obtener_datos(self) -> dict:
        return {
            "codigo":      self.input_codigo.text().strip(),
            "nombre":      self.input_nombre.text().strip(),
            "descripcion": self.input_desc.text().strip(),
            "orden":       int(self.input_orden.text()) if self.input_orden.text() else 0,
        }