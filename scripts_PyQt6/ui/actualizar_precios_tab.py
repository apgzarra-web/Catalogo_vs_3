"""
ui/actualizar_precios_tab.py
-----------------------------
Pestana para actualizar precios desde el Excel exportado del ERP.
Importa PVP 1 (precio venta) y P.M.E. (precio compra).
"""

import logging
import os
from datetime import datetime

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

from scripts_PyQt6.bd.precio_repo import PrecioRepo, CambioPrecio
from scripts_PyQt6.utils.excel_reader import leer_precios_excel

logger = logging.getLogger(__name__)


class ActualizarPreciosTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session  = session
        self.repo     = PrecioRepo(session)
        self.cambios: list[CambioPrecio] = []
        self.ruta_excel = ""
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # Sección superior: Selector de archivo
        layout.addWidget(self._crear_seccion_archivo())

        # Etiqueta de resumen / estado
        self.lbl_resumen = QLabel("Selecciona un archivo Excel para comenzar.")
        self.lbl_resumen.setStyleSheet("color: #555; font-size: 13px; padding: 2px;")
        layout.addWidget(self.lbl_resumen)

        # Tabla de previsualización de cambios
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(6)
        self.tabla.setHorizontalHeaderLabels([
            "Código", "Descripción",
            "P. Venta actual", "P. Venta nuevo", "Diferencia",
            "P.M.E. nuevo"
        ])
        self.tabla.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch)
        for col in [0, 2, 3, 4, 5]:
            self.tabla.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.tabla)

        # Botones de acción inferiores
        layout.addLayout(self._crear_botones_accion())

    def _crear_seccion_archivo(self) -> QWidget:
        widget = QWidget()
        lay = QHBoxLayout(widget)
        lay.setContentsMargins(0, 0, 0, 0)

        self.lbl_archivo = QLabel("Ningun archivo seleccionado")
        self.lbl_archivo.setStyleSheet(
            "color: #333; padding: 4px; border: 1px solid #ccc; border-radius: 3px;")

        btn_seleccionar = QPushButton("Seleccionar archivo Excel...")
        btn_seleccionar.clicked.connect(self._seleccionar_archivo)

        self.btn_cargar = QPushButton("Cargar y previsualizar")
        self.btn_cargar.setEnabled(False)
        self.btn_cargar.clicked.connect(self._cargar_y_previsualizar)

        lay.addWidget(self.lbl_archivo, 1)
        lay.addWidget(btn_seleccionar)
        lay.addWidget(self.btn_cargar)
        return widget

    def _crear_botones_accion(self) -> QHBoxLayout:
        lay = QHBoxLayout()
        self.btn_aplicar  = QPushButton("Aplicar cambios")
        self.btn_aplicar.setEnabled(False)
        self.btn_aplicar.setFixedHeight(36)
        self.btn_aplicar.clicked.connect(self._aplicar_cambios)

        self.btn_cancelar = QPushButton("Cancelar")
        self.btn_cancelar.setEnabled(False)
        self.btn_cancelar.setFixedHeight(36)
        self.btn_cancelar.clicked.connect(self._cancelar)

        lay.addStretch()
        lay.addWidget(self.btn_aplicar)
        lay.addWidget(self.btn_cancelar)
        return lay

    def _seleccionar_archivo(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Excel de precios", "",
            "Archivos Excel (*.xlsx *.xls)"
        )
        if not ruta:
            return
        self.ruta_excel = ruta
        fecha_mod = datetime.fromtimestamp(
            os.path.getmtime(ruta)).strftime("%d/%m/%Y %H:%M")
        self.lbl_archivo.setText(f"{os.path.basename(ruta)}  |  Modificado: {fecha_mod}")
        self.btn_cargar.setEnabled(True)
        self.lbl_resumen.setText("Archivo seleccionado. Pulsa 'Cargar y previsualizar'.")
        self._limpiar_tabla()

    def _cargar_y_previsualizar(self):
        if not self.ruta_excel:
            return
        try:
            precios_excel = leer_precios_excel(self.ruta_excel)
        except (FileNotFoundError, ValueError, ImportError) as e:
            QMessageBox.critical(self, "Error al leer Excel", str(e))
            return

        try:
            self.cambios, sin_cambio, no_en_bd = self.repo.calcular_cambios(precios_excel)
        except Exception as e:
            QMessageBox.critical(self, "Error al calcular cambios", str(e))
            return

        self._poblar_tabla(self.cambios)

        resumen = (
            f"<b>{len(self.cambios)}</b> productos con cambio  "
            f"<b>{sin_cambio}</b> sin cambios  "
            f"<b>{no_en_bd}</b> referencias no presentes en catalogo"
        )
        self.lbl_resumen.setText(resumen)

        tiene_cambios = len(self.cambios) > 0
        self.btn_aplicar.setEnabled(tiene_cambios)
        self.btn_cancelar.setEnabled(tiene_cambios)

        if not tiene_cambios:
            QMessageBox.information(self, "Sin cambios",
                                    "Todos los precios ya estan actualizados.")

    def _poblar_tabla(self, cambios: list[CambioPrecio]):
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for cambio in cambios:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            self.tabla.setItem(fila, 0, QTableWidgetItem(cambio.codigo))
            self.tabla.setItem(fila, 1, QTableWidgetItem(cambio.descripcion))
            self.tabla.setItem(fila, 2, QTableWidgetItem(f"{cambio.precio_actual:.2f} EUR"))
            self.tabla.setItem(fila, 3, QTableWidgetItem(f"{cambio.precio_nuevo:.2f} EUR"))

            dif = cambio.diferencia
            dif_txt = f"+{dif:.2f}" if dif > 0 else f"{dif:.2f}"
            item_dif = QTableWidgetItem(dif_txt)
            item_dif.setForeground(
                QColor("#2e7d32") if dif > 0 else QColor("#c62828"))
            self.tabla.setItem(fila, 4, item_dif)

            pme = cambio.precio_compra_nuevo
            self.tabla.setItem(fila, 5, QTableWidgetItem(
                f"{pme:.2f} EUR" if pme else "-"))

        self.tabla.setSortingEnabled(True)

    def _aplicar_cambios(self):
        if not self.cambios:
            return
        confirm = QMessageBox.question(
            self, "Confirmar actualizacion",
            f"Actualizar precio de <b>{len(self.cambios)} productos</b>?<br><br>"
            "Esta accion no se puede deshacer."
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        try:
            actualizados = self.repo.aplicar_cambios(self.cambios)
            QMessageBox.information(
                self, "Precios actualizados",
                f"Se han actualizado {actualizados} precios correctamente."
            )
            self._cancelar()
        except Exception as e:
            logger.error("Error aplicando cambios: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudieron aplicar:\n{e}")

    def _cancelar(self):
        self.cambios = []
        self._limpiar_tabla()
        self.btn_aplicar.setEnabled(False)
        self.btn_cancelar.setEnabled(False)
        self.lbl_resumen.setText("Selecciona un archivo Excel para comenzar.")

    def _limpiar_tabla(self):
        self.tabla.setRowCount(0)
