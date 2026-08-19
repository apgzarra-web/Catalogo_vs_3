"""
ui/dialogo_promocion.py
Dialogo para crear y editar la cabecera de una Promocion.
"""

from PyQt6.QtWidgets import QLineEdit, QDateEdit, QTextEdit, QMessageBox
from PyQt6.QtCore import QDate

from .dialogo_base import DialogoBase


class DialogoPromocion(DialogoBase):
    def __init__(self, parent=None):
        super().__init__("Promocion", parent)
        self._construir_campos()

    def _construir_campos(self):
        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Ej: Promocion Primavera 2026")
        self.form.addRow("Nombre *:", self.input_nombre)

        self.input_fecha_inicio = QDateEdit()
        self.input_fecha_inicio.setCalendarPopup(True)
        self.input_fecha_inicio.setDate(QDate.currentDate())
        self.input_fecha_inicio.setDisplayFormat("dd/MM/yyyy")
        self.form.addRow("Fecha inicio *:", self.input_fecha_inicio)

        self.input_fecha_fin = QDateEdit()
        self.input_fecha_fin.setCalendarPopup(True)
        self.input_fecha_fin.setDate(QDate.currentDate().addDays(30))
        self.input_fecha_fin.setDisplayFormat("dd/MM/yyyy")
        self.form.addRow("Fecha fin *:", self.input_fecha_fin)

        self.input_observaciones = QTextEdit()
        self.input_observaciones.setPlaceholderText(
            "Ej: Max. 2 cajas por cliente.")
        self.input_observaciones.setFixedHeight(80)
        self.form.addRow("Observaciones:", self.input_observaciones)

    def validar_y_guardar(self):
        if not self.input_nombre.text().strip():
            QMessageBox.warning(self, "Campo obligatorio", "El nombre es obligatorio.")
            return
        if self.input_fecha_fin.date() < self.input_fecha_inicio.date():
            QMessageBox.warning(self, "Fechas incorrectas",
                                "La fecha de fin no puede ser anterior a la de inicio.")
            return
        self.accept()

    def cargar_datos(self, datos):
        self.input_nombre.setText(datos.get("nombre", ""))
        if datos.get("fecha_inicio"):
            d = datos["fecha_inicio"]
            self.input_fecha_inicio.setDate(QDate(d.year, d.month, d.day))
        if datos.get("fecha_fin"):
            d = datos["fecha_fin"]
            self.input_fecha_fin.setDate(QDate(d.year, d.month, d.day))
        self.input_observaciones.setPlainText(datos.get("observaciones", "") or "")

    def obtener_datos(self):
        from datetime import date
        fi = self.input_fecha_inicio.date()
        ff = self.input_fecha_fin.date()
        return {
            "nombre":        self.input_nombre.text().strip(),
            "fecha_inicio":  date(fi.year(), fi.month(), fi.day()),
            "fecha_fin":     date(ff.year(), ff.month(), ff.day()),
            "observaciones": self.input_observaciones.toPlainText().strip() or None,
        }