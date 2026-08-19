import os
from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QPushButton,
    QHBoxLayout, QFileDialog, QMessageBox
)
# Importamos desde tu archivo de configuración centralizado
#from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_DO
from scripts_PyQt6.config_rutas_ZARRA import CARPETA_LOGOS_DO

class DialogoDenominacion(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ficha de Denominación de Origen")
        self.setMinimumWidth(400)

        layout = QFormLayout(self)

        # --- Campos ---
        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Ej: RIOJA")
        layout.addRow("Código:", self.input_codigo)

        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Nombre oficial de la D.O.")
        layout.addRow("Nombre *:", self.input_nombre)

        self.input_descripcion = QLineEdit()
        self.input_descripcion.setPlaceholderText("Breve reseña histórica o zona")
        layout.addRow("Descripción:", self.input_descripcion)

        # --- Logo ---
        self.input_logo = QLineEdit()
        self.input_logo.setReadOnly(True)
        self.btn_logo = QPushButton("Seleccionar...")

        logo_layout = QHBoxLayout()
        logo_layout.addWidget(self.input_logo)
        logo_layout.addWidget(self.btn_logo)
        layout.addRow("Logo:", logo_layout)

        self.btn_logo.clicked.connect(self.seleccionar_logo)

        # --- Botones ---
        self.btn_guardar = QPushButton("Guardar")
        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_guardar.setDefault(True)

        botones_layout = QHBoxLayout()
        botones_layout.addWidget(self.btn_guardar)
        botones_layout.addWidget(self.btn_cancelar)
        layout.addRow(botones_layout)

        self.btn_guardar.clicked.connect(self.validar_y_guardar)
        self.btn_cancelar.clicked.connect(self.reject)

    def seleccionar_logo(self):
        archivo, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar logo D.O.", CARPETA_LOGOS_DO, "Imágenes (*.jpg *.jpeg *.png)"
        )
        if archivo:
            nombre = os.path.splitext(os.path.basename(archivo))[0]
            self.input_logo.setText(nombre)

    def validar_y_guardar(self):
        # El nombre es tan importante como el código para el catálogo
        if not self.input_codigo.text().strip() or not self.input_nombre.text().strip():
            QMessageBox.warning(self, "Campos obligatorios", "El Código y el Nombre no pueden estar vacíos.")
            return
        self.accept()

    def cargar_datos(self, datos):
        self.input_codigo.setText(str(datos.get("codigo", "")))
        self.input_codigo.setDisabled(True) # Bloqueamos el código al editar
        self.input_nombre.setText(datos.get("nombre", ""))
        self.input_descripcion.setText(datos.get("descripcion", ""))
        self.input_logo.setText(datos.get("logo", ""))

    def obtener_datos(self):
        return {
            "codigo": self.input_codigo.text().strip().upper(),
            "nombre": self.input_nombre.text().strip(),
            "descripcion": self.input_descripcion.text().strip(),
            "logo": self.input_logo.text().strip()
        }