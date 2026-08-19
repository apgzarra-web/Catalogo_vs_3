"""
ui/proveedores_tab.py
---------------------
Tab de gestión de Proveedores.

Cambios respecto a la versión anterior:
  - Usa ProveedorRepo en vez de session.query() directo
  - Dict por codigo para lookup seguro (corrige bug de índices con sorting)
  - _abrir_dialogo_proveedor() unificado para add y editar
  - editar completa todos los campos (antes faltaban tagline y logo)
  - try/except en eliminar (antes sin protección)
  - mostrar_logo() usa utils/imagenes.buscar_imagen()
  - Comentarios de desarrollo eliminados
"""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QMessageBox, QHeaderView
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from scripts_PyQt6.bd.proveedor_repo import ProveedorRepo
from scripts_PyQt6.models import Proveedor
from scripts_PyQt6.ui.dialogo_proveedor import DialogoProveedor
from scripts_PyQt6.utils.imagenes import buscar_imagen
#from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_PROVEEDORES
from scripts_PyQt6.config_rutas_ZARRA import CARPETA_LOGOS_PROVEEDORES
from scripts_PyQt6.ui.widgets.buscador_tabla import BuscadorTabla

logger = logging.getLogger(__name__)


class ProveedoresTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.repo = ProveedorRepo(session)
        self.proveedores: dict[int, Proveedor] = {}  # {codigo: objeto}
        self.init_ui()
        self.cargar_datos()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        layout = QHBoxLayout(self)

        # Tabla
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Código", "Nombre", "Web", "Tagline"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.itemSelectionChanged.connect(self.mostrar_logo)
        # Buscador — encima de la tabla
        buscador_layout = QVBoxLayout()
        self.buscador = BuscadorTabla(self.tabla, placeholder="Buscar proveedor...")
        buscador_layout.addWidget(self.buscador)
        buscador_layout.addWidget(self.tabla)

        layout.addLayout(buscador_layout, 3)

        # Panel derecho
        panel = QVBoxLayout()
        layout.addLayout(panel, 1)

        self.label_logo = QLabel("Sin logo")
        self.label_logo.setFixedSize(200, 200)
        self.label_logo.setStyleSheet("border: 1px solid #ddd; background: #f9f9f9;")
        self.label_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel.addWidget(self.label_logo)

        self.btn_add  = QPushButton("➕ Añadir Proveedor")
        self.btn_edit = QPushButton("✏️ Editar Proveedor")
        self.btn_del  = QPushButton("🗑️ Eliminar Proveedor")
        for btn in [self.btn_add, self.btn_edit, self.btn_del]:
            panel.addWidget(btn)
        panel.addStretch()

        self.btn_add.clicked.connect(self.abrir_dialogo_add)
        self.btn_edit.clicked.connect(self.abrir_dialogo_editar)
        self.btn_del.clicked.connect(self.eliminar_proveedor)

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargar_datos(self):
        try:
            resultados = self.repo.todos()
            self.proveedores = {p.codigo: p for p in resultados}
            self.actualizar_tabla()
        except Exception as e:
            logger.error("Error cargando proveedores: %s", e)
            QMessageBox.critical(self, "Error BD", f"No se pudieron cargar los proveedores:\n{e}")

    def actualizar_tabla(self):
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for codigo, prov in self.proveedores.items():
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            item_codigo = QTableWidgetItem(str(prov.codigo))
            item_codigo.setData(Qt.ItemDataRole.UserRole, prov.codigo)
            self.tabla.setItem(fila, 0, item_codigo)
            self.tabla.setItem(fila, 1, QTableWidgetItem(prov.nombre or ""))
            self.tabla.setItem(fila, 2, QTableWidgetItem(prov.web or ""))
            self.tabla.setItem(fila, 3, QTableWidgetItem(prov.tagline or ""))

        self.tabla.setSortingEnabled(True)

    # ------------------------------------------------------------------
    # Diálogo unificado add / editar
    # ------------------------------------------------------------------

    def _abrir_dialogo_proveedor(self, prov_obj: Proveedor | None = None):
        dialogo = DialogoProveedor(self)

        if prov_obj:
            dialogo.cargar_datos({
                "codigo":  prov_obj.codigo,
                "nombre":  prov_obj.nombre,
                "web":     prov_obj.web,
                "tagline": prov_obj.tagline,
                "logo":    prov_obj.logo,
            })

        if not dialogo.exec():
            return

        datos = dialogo.obtener_datos()

        try:
            if prov_obj:
                # Modo editar — actualizar todos los campos
                prov_obj.nombre  = datos["nombre"]
                prov_obj.web     = datos["web"]
                prov_obj.tagline = datos["tagline"]
                prov_obj.logo    = datos["logo"]
                self.repo.guardar()
            else:
                # Modo añadir
                nuevo = Proveedor(
                    codigo=int(datos["codigo"]),
                    nombre=datos["nombre"],
                    web=datos["web"],
                    tagline=datos["tagline"],
                    logo=datos["logo"],
                )
                self.repo.añadir(nuevo)

            self.cargar_datos()

        except Exception as e:
            logger.error("Error guardando proveedor: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")
            self.cargar_datos()

    def abrir_dialogo_add(self):
        self._abrir_dialogo_proveedor()

    def abrir_dialogo_editar(self):
        prov = self._obtener_proveedor_seleccionado()
        if prov:
            self._abrir_dialogo_proveedor(prov)

    # ------------------------------------------------------------------
    # Eliminar
    # ------------------------------------------------------------------

    def eliminar_proveedor(self):
        prov = self._obtener_proveedor_seleccionado()
        if not prov:
            return

        confirm = QMessageBox.question(
            self, "Confirmar",
            f"¿Eliminar el proveedor '{prov.nombre}'?"
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repo.eliminar(prov)
            self.cargar_datos()
        except Exception as e:
            logger.error("Error eliminando proveedor: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")
            self.cargar_datos()

    # ------------------------------------------------------------------
    # Logo
    # ------------------------------------------------------------------

    def mostrar_logo(self):
        self.label_logo.clear()
        fila = self.tabla.currentRow()

        if fila < 0:
            self.label_logo.setText("Sin logo")
            return

        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        prov = self.proveedores.get(codigo)

        if not prov or not prov.logo:
            self.label_logo.setText("Sin logo")
            return

        ruta = buscar_imagen(prov.logo, CARPETA_LOGOS_PROVEEDORES)
        if ruta:
            pix = QPixmap(ruta).scaled(
                200, 200,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.label_logo.setPixmap(pix)
        else:
            self.label_logo.setText("No encontrado")

    # ------------------------------------------------------------------
    # Helper interno
    # ------------------------------------------------------------------

    def _obtener_proveedor_seleccionado(self) -> Proveedor | None:
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un proveedor primero.")
            return None
        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        prov = self.proveedores.get(codigo)
        if not prov:
            QMessageBox.warning(self, "Error", "No se encontró el proveedor seleccionado.")
        return prov