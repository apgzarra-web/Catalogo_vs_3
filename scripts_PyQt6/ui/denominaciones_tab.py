"""
ui/denominaciones_tab.py
-------------------------
Tab de gestión de Denominaciones de Origen.

Cambios respecto a la versión anterior:
  - Buscador en tiempo real
  - Bug índice corregido: dict por codigo en vez de lista
    (mostrar_logo usaba índice visual que no coincide con sorting)
  - UserRole en columna código para lookup seguro
  - DenominacionRepo en vez de session.query() directo
  - try/except en eliminar (antes sin protección completa)
  - buscar_imagen de utils/imagenes en vez de bucle inline
  - EXTENSIONES_LOGO eliminada (centralizada en utils/imagenes)
  - Línea suelta 'Denominacion' eliminada (bug de sintaxis)
  - Botones en líneas separadas (consistencia con resto de tabs)
"""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QMessageBox, QHeaderView
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from scripts_PyQt6.models import Denominacion
from scripts_PyQt6.ui.dialogo_denominacion import DialogoDenominacion
from scripts_PyQt6.bd.denominacion_repo import DenominacionRepo
from scripts_PyQt6.utils.imagenes import buscar_imagen
from scripts_PyQt6.ui.widgets.buscador_tabla import BuscadorTabla
#from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_DO
from scripts_PyQt6.config_rutas_ZARRA import CARPETA_LOGOS_DO

logger = logging.getLogger(__name__)


class DenominacionesTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.repo = DenominacionRepo(session)
        self.denominaciones: dict[int, Denominacion] = {}  # {codigo: objeto}
        self.init_ui()
        self.cargar_datos()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        layout = QHBoxLayout(self)

        # Panel izquierdo — buscador + tabla
        panel_izq = QVBoxLayout()

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(3)
        self.tabla.setHorizontalHeaderLabels(["Código", "Nombre", "Descripción"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.itemSelectionChanged.connect(self.mostrar_logo)

        self.buscador = BuscadorTabla(self.tabla, placeholder="Buscar denominación...")
        panel_izq.addWidget(self.buscador)
        panel_izq.addWidget(self.tabla)

        layout.addWidget(self._wrap(panel_izq), 3)

        # Panel derecho — logo + botones
        panel_der = QVBoxLayout()

        self.label_logo = QLabel("Sin logo")
        self.label_logo.setFixedSize(200, 200)
        self.label_logo.setStyleSheet(
            "border: 1px solid #ddd; background: #fafafa; border-radius: 4px;"
        )
        self.label_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_der.addWidget(self.label_logo)

        self.btn_add  = QPushButton("➕ Añadir D.O.")
        self.btn_edit = QPushButton("✏️ Editar D.O.")
        self.btn_del  = QPushButton("🗑️ Eliminar D.O.")
        for btn in [self.btn_add, self.btn_edit, self.btn_del]:
            panel_der.addWidget(btn)
        panel_der.addStretch()

        layout.addLayout(panel_der, 1)

        self.btn_add.clicked.connect(self.abrir_dialogo_add)
        self.btn_edit.clicked.connect(self.abrir_dialogo_editar)
        self.btn_del.clicked.connect(self.eliminar_denominacion)

    def _wrap(self, vbox: QVBoxLayout) -> QWidget:
        """Envuelve un QVBoxLayout en un QWidget para añadirlo a un QHBoxLayout."""
        w = QWidget()
        w.setLayout(vbox)
        return w

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargar_datos(self):
        try:
            resultados = self.repo.todos()
            self.denominaciones = {d.codigo: d for d in resultados}
            self.actualizar_tabla()
        except Exception as e:
            logger.error("Error cargando denominaciones: %s", e)
            QMessageBox.critical(self, "Error BD", f"No se pudieron cargar las denominaciones:\n{e}")

    def actualizar_tabla(self):
        self.buscador.limpiar()
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for codigo, obj in self.denominaciones.items():
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            item_codigo = QTableWidgetItem(str(obj.codigo))
            item_codigo.setData(Qt.ItemDataRole.UserRole, obj.codigo)
            self.tabla.setItem(fila, 0, item_codigo)
            self.tabla.setItem(fila, 1, QTableWidgetItem(obj.nombre or ""))
            self.tabla.setItem(fila, 2, QTableWidgetItem(obj.descripcion or ""))

        self.tabla.setSortingEnabled(True)

    # ------------------------------------------------------------------
    # Diálogo unificado add / editar
    # ------------------------------------------------------------------

    def _abrir_dialogo_denominacion(self, obj: Denominacion | None = None):
        dialogo = DialogoDenominacion(self)

        if obj:
            dialogo.cargar_datos({
                "codigo":      obj.codigo,
                "nombre":      obj.nombre,
                "descripcion": obj.descripcion,
                "logo":        obj.logo,
            })

        if not dialogo.exec():
            return

        datos = dialogo.obtener_datos()

        try:
            if obj:
                obj.nombre      = datos.get("nombre")
                obj.descripcion = datos.get("descripcion")
                obj.logo        = datos.get("logo")
                self.repo.guardar()
            else:
                nueva = Denominacion(**datos)
                self.repo.añadir(nueva)

            self.cargar_datos()

        except Exception as e:
            logger.error("Error guardando denominación: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")
            self.cargar_datos()

    def abrir_dialogo_add(self):
        self._abrir_dialogo_denominacion()

    def abrir_dialogo_editar(self):
        obj = self._obtener_denominacion_seleccionada()
        if obj:
            self._abrir_dialogo_denominacion(obj)

    # ------------------------------------------------------------------
    # Eliminar
    # ------------------------------------------------------------------

    def eliminar_denominacion(self):
        obj = self._obtener_denominacion_seleccionada()
        if not obj:
            return

        confirm = QMessageBox.question(
            self, "Confirmar",
            f"¿Eliminar la D.O. '{obj.nombre}'?"
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repo.eliminar(obj)
            self.label_logo.clear()
            self.label_logo.setText("Sin logo")
            self.cargar_datos()
        except Exception as e:
            logger.error("Error eliminando denominación: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")
            self.cargar_datos()

    # ------------------------------------------------------------------
    # Logo
    # ------------------------------------------------------------------

    def mostrar_logo(self):
        self.label_logo.clear()
        fila = self.tabla.currentRow()

        if fila < 0:
            self.label_logo.setText("Selecciona una D.O.")
            return

        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        obj    = self.denominaciones.get(codigo)

        if not obj or not obj.logo:
            self.label_logo.setText("Sin logo asignado")
            return

        ruta = buscar_imagen(obj.logo, CARPETA_LOGOS_DO)
        if ruta:
            pix = QPixmap(ruta).scaled(
                190, 190,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.label_logo.setPixmap(pix)
        else:
            self.label_logo.setText("Imagen no encontrada")

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    def _obtener_denominacion_seleccionada(self) -> Denominacion | None:
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona una D.O. primero.")
            return None
        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        obj    = self.denominaciones.get(codigo)
        if not obj:
            QMessageBox.warning(self, "Error", "No se encontró la denominación seleccionada.")
        return obj