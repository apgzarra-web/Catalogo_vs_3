"""
ui/dialogo_hoja.py
------------------
Diálogo para añadir y editar Hojas.
Hereda de DialogoBase — solo implementa los campos específicos.


  - Hereda de DialogoBase (parent, botones y layout centralizados)
  - Usa QSpinBox para orden (más correcto que QLineEdit + QIntValidator)
  - Fallo silencioso en cargar_hoja corregido — avisa y cierra si no encuentra
  - La lógica de BD (guardar_hoja) se elimina — ahora está en HojaRepo
"""

from PyQt6.QtWidgets import QLineEdit, QSpinBox, QMessageBox

from .dialogo_base import DialogoBase
from scripts_PyQt6.models import Hoja


class DialogoHoja(DialogoBase):
    def __init__(self, session, id_hoja=None, parent=None):
        titulo = "Editar Hoja" if id_hoja else "Nueva Hoja"
        super().__init__(titulo, parent)

        self.session  = session
        self.id_hoja  = id_hoja
        self.hoja_obj = None  # objeto Hoja cargado en modo edición

        self._construir_campos()

        if self.id_hoja:
            self._cargar_hoja()

    # ------------------------------------------------------------------
    # Construcción de campos
    # ------------------------------------------------------------------

    def _construir_campos(self):
        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText('Ej: "SIDRA", "VINO"')
        self.form.addRow("Nombre *:", self.input_nombre)

        self.input_orden = QSpinBox()
        self.input_orden.setMinimum(0)
        self.input_orden.setMaximum(999)
        self.form.addRow("Orden:", self.input_orden)

    # ------------------------------------------------------------------
    # Carga desde BD (modo edición)
    # ------------------------------------------------------------------

    def _cargar_hoja(self):
        self.hoja_obj = self.session.query(Hoja).filter_by(id=self.id_hoja).first()
        if not self.hoja_obj:
            QMessageBox.warning(self, "Error", "No se encontró la hoja en la base de datos.")
            self.reject()
            return
        self.input_nombre.setText(self.hoja_obj.nombre or "")
        self.input_orden.setValue(self.hoja_obj.orden or 0)

    # ------------------------------------------------------------------
    # Validación y guardado
    # ------------------------------------------------------------------

    def validar_y_guardar(self):
        nombre = self.input_nombre.text().strip()
        if not nombre:
            QMessageBox.warning(self, "Campo obligatorio", "El nombre es obligatorio.")
            return

        # Modo nuevo: crear objeto
        if not self.hoja_obj:
            self.hoja_obj = Hoja()
            self.session.add(self.hoja_obj)

        self.hoja_obj.nombre = nombre
        self.hoja_obj.orden  = self.input_orden.value()

        try:
            self.session.commit()
            self.accept()
        except Exception as e:
            self.session.rollback()
            QMessageBox.critical(self, "Error", f"No se pudo guardar: {e}")

    # ------------------------------------------------------------------
    # cargar_datos / obtener_datos (interfaz DialogoBase)
    # ------------------------------------------------------------------

    def cargar_datos(self, datos: dict):
        """No se usa externamente — la carga se hace desde BD en _cargar_hoja."""
        pass

    def obtener_datos(self) -> dict:
        return {
            "nombre": self.input_nombre.text().strip(),
            "orden":  self.input_orden.value(),
        }