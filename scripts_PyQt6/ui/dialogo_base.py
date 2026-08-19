"""
ui/dialogo_base.py
------------------
Clase base para todos los diálogos del proyecto.
Elimina el 60% de código duplicado entre:
  - DialogoFamilia
  - DialogoProveedor
  - DialogoProducto
  - DialogoHoja

Proporciona:
  - Layout estándar (QVBoxLayout raíz + QFormLayout para campos + QHBoxLayout para botones)
  - Botones Guardar / Cancelar consistentes en todos los diálogos
  - Método validar_y_guardar() sobreescribible
  - Método _añadir_campo_logo() reutilizable para campos de selección de imagen
"""

import os
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QPushButton, QLineEdit, QFileDialog
)
from PyQt6.QtCore import Qt


class DialogoBase(QDialog):
    def __init__(self, titulo: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(titulo)
        self.setMinimumWidth(420)

        # Layout raíz
        self._layout_raiz = QVBoxLayout(self)

        # Layout de campos (subclases añaden filas aquí)
        self.form = QFormLayout()
        self.form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.DontWrapRows)
        self._layout_raiz.addLayout(self.form)

        # Espacio entre campos y botones
        self._layout_raiz.addSpacing(8)

        # Botones
        self._construir_botones()

    # ------------------------------------------------------------------
    # Botones estándar
    # ------------------------------------------------------------------

    def _construir_botones(self):
        self.btn_guardar   = QPushButton("Guardar")
        self.btn_cancelar  = QPushButton("Cancelar")
        self.btn_guardar.setDefault(True)

        fila = QHBoxLayout()
        fila.addStretch()
        fila.addWidget(self.btn_guardar)
        fila.addWidget(self.btn_cancelar)

        self.btn_guardar.clicked.connect(self.validar_y_guardar)
        self.btn_cancelar.clicked.connect(self.reject)

        self._layout_raiz.addLayout(fila)

    # ------------------------------------------------------------------
    # Helper: campo de logo/imagen reutilizable
    # ------------------------------------------------------------------

    def _añadir_campo_logo(self, etiqueta: str, carpeta_inicial: str) -> QLineEdit:
        """
        Añade una fila al formulario con un QLineEdit (readonly) y un
        botón 'Seleccionar…' que abre un QFileDialog en `carpeta_inicial`.
        Devuelve el QLineEdit para que la subclase lo guarde en self.
        """
        input_logo = QLineEdit()
        input_logo.setReadOnly(True)

        btn_examinar = QPushButton("Seleccionar…")

        fila = QHBoxLayout()
        fila.addWidget(input_logo)
        fila.addWidget(btn_examinar)

        self.form.addRow(etiqueta, fila)

        # Capturamos carpeta_inicial en el closure
        def _seleccionar():
            archivo, _ = QFileDialog.getOpenFileName(
                self, "Seleccionar imagen", carpeta_inicial,
                "Imágenes (*.png *.jpg *.jpeg)"
            )
            if archivo:
                nombre = os.path.splitext(os.path.basename(archivo))[0]
                input_logo.setText(nombre)

        btn_examinar.clicked.connect(_seleccionar)
        return input_logo

    # ------------------------------------------------------------------
    # Interfaz para subclases
    # ------------------------------------------------------------------

    def validar_y_guardar(self):
        """
        Sobreescribir en subclases para añadir validación antes de aceptar.
        Por defecto simplemente acepta.
        """
        self.accept()

    def cargar_datos(self, datos: dict):
        """Sobreescribir en subclases para rellenar campos en modo edición."""
        raise NotImplementedError

    def obtener_datos(self) -> dict:
        """Sobreescribir en subclases para devolver los datos del formulario."""
        raise NotImplementedError