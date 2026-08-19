"""
ui/hojas_tab.py
---------------
Tab de gestión de Hojas.

Cambios respecto a la versión anterior:
  - Usa HojaRepo en vez de session.query() directo
  - _abrir_dialogo_hoja() unificado para add y editar
  - try/except en eliminar (antes sin protección)
  - Fallo silencioso en eliminar corregido → avisa si no encuentra la hoja
  - Fallo silencioso sin selección en eliminar → avisa al usuario
  - setSectionResizeMode eliminado de editar_hoja (era copy-paste accidental)
  - Columna ID oculta (dato interno, no relevante para el usuario)
  - QTableWidget en vez de QTableView (consistente con resto de tabs)
  - Emojis en botones (consistente con resto de tabs)
"""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt

from scripts_PyQt6.bd.hoja_repo import HojaRepo
from scripts_PyQt6.models import Hoja
from scripts_PyQt6.ui.dialogo_hoja import DialogoHoja
from scripts_PyQt6.ui.widgets.buscador_tabla import BuscadorTabla

logger = logging.getLogger(__name__)


class HojasTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.repo = HojaRepo(session)
        self.hojas: dict[int, Hoja] = {}  # {id: objeto}
        self.init_ui()
        self.cargar_datos()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        layout = QVBoxLayout(self)

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "Orden"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setColumnHidden(0, True)  # ID interno, no relevante para el usuario
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["ID", "Nombre", "Orden"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.setColumnHidden(0, True)

        self.buscador = BuscadorTabla(self.tabla, placeholder="Buscar hoja...")
        layout.addWidget(self.buscador)
        layout.addWidget(self.tabla)

        btn_layout = QHBoxLayout()
        self.btn_nuevo   = QPushButton("➕ Nueva Hoja")
        self.btn_editar  = QPushButton("✏️ Editar Hoja")
        self.btn_eliminar = QPushButton("🗑️ Eliminar Hoja")

        for btn in [self.btn_nuevo, self.btn_editar, self.btn_eliminar]:
            btn_layout.addWidget(btn)
        layout.addLayout(btn_layout)

        self.btn_nuevo.clicked.connect(self.agregar_hoja)
        self.btn_editar.clicked.connect(self.editar_hoja)
        self.btn_eliminar.clicked.connect(self.eliminar_hoja)

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargar_datos(self):
        try:
            resultados = self.repo.todos()
            self.hojas = {h.id: h for h in resultados}
            self.actualizar_tabla()
        except Exception as e:
            logger.error("Error cargando hojas: %s", e)
            QMessageBox.critical(self, "Error BD", f"No se pudieron cargar las hojas:\n{e}")

    def actualizar_tabla(self):
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for hoja_id, hoja in self.hojas.items():
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            item_id = QTableWidgetItem(str(hoja.id))
            item_id.setData(Qt.ItemDataRole.UserRole, hoja.id)
            self.tabla.setItem(fila, 0, item_id)
            self.tabla.setItem(fila, 1, QTableWidgetItem(hoja.nombre or ""))
            self.tabla.setItem(fila, 2, QTableWidgetItem(str(hoja.orden)))

        self.tabla.setSortingEnabled(True)

    # ------------------------------------------------------------------
    # Diálogo unificado add / editar
    # ------------------------------------------------------------------

    def _abrir_dialogo_hoja(self, id_hoja: int | None = None):
        dialogo = DialogoHoja(self.session, id_hoja, parent=self)
        if dialogo.exec():
            self.cargar_datos()

    def agregar_hoja(self):
        self._abrir_dialogo_hoja()

    def editar_hoja(self):
        hoja = self._obtener_hoja_seleccionada()
        if hoja:
            self._abrir_dialogo_hoja(hoja.id)

    # ------------------------------------------------------------------
    # Eliminar
    # ------------------------------------------------------------------

    def eliminar_hoja(self):
        hoja = self._obtener_hoja_seleccionada()
        if not hoja:
            return

        confirm = QMessageBox.question(
            self, "Confirmar",
            f"¿Eliminar la hoja '{hoja.nombre}'?"
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repo.eliminar(hoja)
            self.cargar_datos()
        except Exception as e:
            logger.error("Error eliminando hoja: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")
            self.cargar_datos()

    # ------------------------------------------------------------------
    # Helper interno
    # ------------------------------------------------------------------

    def _obtener_hoja_seleccionada(self) -> Hoja | None:
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona una hoja primero.")
            return None
        hoja_id = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        hoja = self.hojas.get(hoja_id)
        if not hoja:
            QMessageBox.warning(self, "Error", "No se encontró la hoja seleccionada.")
        return hoja