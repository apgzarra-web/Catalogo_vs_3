"""
ui/productos_tab.py
-------------------
Tab de gestión de Productos.

Cambios:
  - Buscador en tiempo real
  - Botón Añadir — crea producto nuevo desde cero
  - Botón Eliminar — elimina definitivamente de BD
  - Editar ampliado — todos los campos del producto
  - UserRole en columna código para lookup seguro con sorting
"""

import logging
import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QLabel, QMessageBox, QHeaderView
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from scripts_PyQt6.bd.producto_repo import ProductoRepo
from scripts_PyQt6.models import Producto
from scripts_PyQt6.ui.dialogo_producto import DialogoProducto
from scripts_PyQt6.utils.filtros import tiene_filtro, filtros_a_dict, dict_a_filtros
from scripts_PyQt6.ui.widgets.buscador_tabla import BuscadorTabla
from scripts_PyQt6.config_rutas_APG import CARPETA_FOTOS_PRODUCTOS

logger = logging.getLogger(__name__)


class ProductosTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.repo = ProductoRepo(session)
        self.init_ui()
        self.cargar_desde_db()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        # Layout principal horizontal unificado
        layout = QHBoxLayout(self)

        # Panel izquierdo — Buscador + Tabla
        panel_izq = QVBoxLayout()

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels(["Código", "Descripción", "Precio", "Ast", "Leo"])
        self.tabla.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tabla.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.itemSelectionChanged.connect(self.mostrar_foto)

        self.buscador = BuscadorTabla(self.tabla, placeholder="Buscar producto...")
        panel_izq.addWidget(self.buscador)
        panel_izq.addWidget(self.tabla)

        layout.addLayout(panel_izq, 3)

        # Panel derecho — Foto + Botones de acción verticales
        panel_der = QVBoxLayout()

        self.label_foto = QLabel("Sin foto")
        self.label_foto.setFixedSize(200, 220)
        self.label_foto.setStyleSheet(
            "border: 1px solid #ddd; background: #fafafa; border-radius: 4px;"
        )
        self.label_foto.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_der.addWidget(self.label_foto)

        self.btn_add    = QPushButton("➕ Añadir Producto")
        self.btn_edit   = QPushButton("✏️ Editar Producto")
        self.btn_delete = QPushButton("🗑️ Eliminar Producto")
        
        for btn in [self.btn_add, self.btn_edit, self.btn_delete]:
            panel_der.addWidget(btn)
            
        panel_der.addStretch()

        layout.addLayout(panel_der, 1)

        # Conexiones
        self.btn_add.clicked.connect(self.abrir_dialogo_add)
        self.btn_edit.clicked.connect(self.abrir_dialogo_editar)
        self.btn_delete.clicked.connect(self.eliminar_producto)

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargar_desde_db(self):
        try:
            productos = self.repo.todos()
            self.actualizar_tabla(productos)
        except Exception as e:
            logger.error("Error cargando productos: %s", e)
            QMessageBox.critical(self, "Error BD", f"No se pudieron cargar los productos:\n{e}")

    def actualizar_tabla(self, productos: list):
        self.buscador.limpiar()
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for p in productos:
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            item_codigo = QTableWidgetItem(str(p.codigo))
            item_codigo.setData(Qt.ItemDataRole.UserRole, p.codigo)
            self.tabla.setItem(fila, 0, item_codigo)
            self.tabla.setItem(fila, 1, QTableWidgetItem(p.nombre or ""))
            self.tabla.setItem(fila, 2, QTableWidgetItem(f"{p.precio:.2f} €" if p.precio else ""))
            filtros_str = p.filtros or ""
            self.tabla.setItem(fila, 3, QTableWidgetItem("X" if tiene_filtro(filtros_str, "AS") else ""))
            self.tabla.setItem(fila, 4, QTableWidgetItem("X" if tiene_filtro(filtros_str, "LE") else ""))

        self.tabla.setSortingEnabled(True)

    # ------------------------------------------------------------------
    # Añadir
    # ------------------------------------------------------------------

    def abrir_dialogo_add(self):
        dialogo = DialogoProducto(self.session, self)
        if not dialogo.exec():
            return

        datos = dialogo.obtener_datos()
        try:
            nuevo = Producto(
                codigo=int(datos["codigo"]),
                nombre=datos["nombre"],
                proveedor_id=datos["proveedor_id"],
                familia_id=datos["familia_id"],
                denominacion_id=datos["denominacion_id"],
                hoja=datos["hoja"],
                precio=datos["precio"],
                unidades=datos["unidades"],
                promocion=datos["promocion"],
                sin_cargo=datos["sin_cargo"],
                filtros=datos["filtros"],
                metadata_url=datos["metadata_url"],
            )
            self.session.add(nuevo)
            self.repo._commit_seguro()
            self.cargar_desde_db()
        except Exception as e:
            logger.error("Error añadiendo producto: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo añadir el producto:\n{e}")
            self.cargar_desde_db()

    # ------------------------------------------------------------------
    # Editar
    # ------------------------------------------------------------------

    def abrir_dialogo_editar(self):
        producto = self._obtener_producto_seleccionado()
        if not producto:
            return

        dialogo = DialogoProducto(self.session, self)
        dialogo.cargar_datos({
            "codigo":          producto.codigo,
            "nombre":          producto.nombre,
            "proveedor_id":    producto.proveedor_id,
            "familia_id":      producto.familia_id,
            "denominacion_id": producto.denominacion_id,
            "hoja":            producto.hoja,
            "precio":          producto.precio,
            "unidades":        producto.unidades,
            "promocion":       producto.promocion,
            "sin_cargo":       producto.sin_cargo,
            "filtros":         producto.filtros,
            "metadata_url":    producto.metadata_url,
        })

        if not dialogo.exec():
            return

        datos = dialogo.obtener_datos()
        try:
            producto.nombre          = datos["nombre"]
            producto.proveedor_id    = datos["proveedor_id"]
            producto.familia_id      = datos["familia_id"]
            producto.denominacion_id = datos["denominacion_id"]
            producto.hoja            = datos["hoja"]
            producto.precio          = datos["precio"]
            producto.unidades        = datos["unidades"]
            producto.promocion       = datos["promocion"]
            producto.sin_cargo       = datos["sin_cargo"]
            producto.filtros         = datos["filtros"]
            producto.metadata_url    = datos["metadata_url"]
            self.repo.guardar()
            self.cargar_desde_db()
        except Exception as e:
            logger.error("Error editando producto: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")
            self.cargar_desde_db()

    # ------------------------------------------------------------------
    # Eliminar
    # ------------------------------------------------------------------

    def eliminar_producto(self):
        producto = self._obtener_producto_seleccionado()
        if not producto:
            return

        confirm = QMessageBox.question(
            self, "Confirmar eliminación",
            f"¿Eliminar el producto '{producto.nombre}'?\n\nEsta acción no se puede deshacer."
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.session.delete(producto)
            self.repo._commit_seguro()
            self.cargar_desde_db()
        except Exception as e:
            logger.error("Error eliminando producto: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")
            self.cargar_desde_db()

    # ------------------------------------------------------------------
    # Foto
    # ------------------------------------------------------------------

    def mostrar_foto(self):
        self.label_foto.clear()
        fila = self.tabla.currentRow()
        if fila < 0:
            self.label_foto.setText("Sin foto")
            return

        codigo = str(self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole))
        for ext in [".jpg", ".jpeg", ".png"]:
            ruta = os.path.join(CARPETA_FOTOS_PRODUCTOS, codigo + ext)
            if os.path.exists(ruta):
                pix = QPixmap(ruta).scaled(
                    200, 250,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.label_foto.setPixmap(pix)
                return
        self.label_foto.setText("Foto no encontrada")

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    def _obtener_producto_seleccionado(self) -> Producto | None:
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un producto primero.")
            return None
        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        producto = self.repo.por_codigo(codigo)
        if not producto:
            QMessageBox.warning(self, "Error", "No se encontró el producto en la base de datos.")
        return producto
