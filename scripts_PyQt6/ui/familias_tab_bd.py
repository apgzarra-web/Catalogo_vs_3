"""
ui/familias_tab.py
------------------
Tab de gestión de Familias.

Cambios respecto a la versión anterior:
  - Usa FamiliaRepo en vez de session.query() directo
  - Dict por codigo para lookup seguro (evita bug de índices con sorting)
  - _abrir_dialogo_familia() unificado para add y editar
  - Resincronización con BD tras cualquier error (rollback no desincroniza dict)
  - reordenar_todo() conectado al flujo de edición
  - mostrar_logo() usa utils/imagenes.buscar_imagen()
  - Código muerto eliminado
"""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QLabel, QHeaderView
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from scripts_PyQt6.bd.familia_repo import FamiliaRepo
from scripts_PyQt6.models import Familia
from scripts_PyQt6.ui.dialogo_familia import DialogoFamilia
from scripts_PyQt6.utils.imagenes import buscar_imagen
from scripts_PyQt6.config_rutas_APG import CARPETA_LOGOS_DO
from scripts_PyQt6.ui.widgets.buscador_tabla import BuscadorTabla

logger = logging.getLogger(__name__)


class FamiliasTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.repo    = FamiliaRepo(session)
        self.familias: dict[int, Familia] = {}  # {codigo: objeto}
        self.init_ui()
        self.cargar_datos()

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def init_ui(self):
        # Layout principal horizontal (Idéntico a Proveedores y Denominaciones)
        layout = QHBoxLayout(self)

        # Panel izquierdo — Buscador + Tabla
        panel_izq = QVBoxLayout()

        self.tabla = QTableWidget()
        self.tabla.setColumnCount(4)
        self.tabla.setHorizontalHeaderLabels(["Código", "Nombre", "Descripción", "Orden"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tabla.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabla.itemSelectionChanged.connect(self.mostrar_logo)

        self.buscador = BuscadorTabla(self.tabla, placeholder="Buscar familia...")
        panel_izq.addWidget(self.buscador)
        panel_izq.addWidget(self.tabla)

        layout.addLayout(panel_izq, 3)

        # Panel derecho — Logo + Botones de acción verticales
        panel_der = QVBoxLayout()

        self.preview = QLabel("Sin logo")
        self.preview.setFixedSize(200, 200)
        self.preview.setStyleSheet(
            "border: 1px solid #ddd; background: #fafafa; border-radius: 4px;"
        )
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        panel_der.addWidget(self.preview)

        self.btn_add    = QPushButton("➕ Añadir Familia")
        self.btn_edit   = QPushButton("✏️ Editar Familia")
        self.btn_delete = QPushButton("🗑️ Eliminar Familia")
        
        for btn in [self.btn_add, self.btn_edit, self.btn_delete]:
            panel_der.addWidget(btn)
            
        panel_der.addStretch()

        layout.addLayout(panel_der, 1)

        # Conexiones
        self.btn_add.clicked.connect(self.abrir_dialogo_add)
        self.btn_edit.clicked.connect(self.abrir_dialogo_editar)
        self.btn_delete.clicked.connect(self.eliminar_familia)

    # ------------------------------------------------------------------
    # Carga de datos
    # ------------------------------------------------------------------

    def cargar_datos(self):
        """Recarga desde BD y actualiza tabla. Siempre resincroniza el dict."""
        try:
            resultados = self.repo.todos()
            self.familias = {f.codigo: f for f in resultados}
            self.actualizar_tabla()
        except Exception as e:
            logger.error("Error cargando familias: %s", e)
            QMessageBox.critical(self, "Error BD", f"No se pudieron cargar las familias:\n{e}")

    def actualizar_tabla(self):
        self.tabla.setSortingEnabled(False)
        self.tabla.setRowCount(0)

        for codigo, f in self.familias.items():
            fila = self.tabla.rowCount()
            self.tabla.insertRow(fila)

            item_codigo = QTableWidgetItem(str(f.codigo))
            item_codigo.setData(Qt.ItemDataRole.UserRole, f.codigo)  # para lookup seguro
            self.tabla.setItem(fila, 0, item_codigo)
            self.tabla.setItem(fila, 1, QTableWidgetItem(f.nombre or ""))
            self.tabla.setItem(fila, 2, QTableWidgetItem(f.descripcion or ""))
            self.tabla.setItem(fila, 3, QTableWidgetItem(str(f.orden)))

        self.tabla.setSortingEnabled(True)

    # ------------------------------------------------------------------
    # Diálogo unificado add / editar
    # ------------------------------------------------------------------

    def _abrir_dialogo_familia(self, familia_obj: Familia | None = None):
        """
        Abre el diálogo en modo add (familia_obj=None) o editar.
        Unifica abrir_dialogo_add y abrir_dialogo_editar.
        """
        dialogo = DialogoFamilia(self)

        if familia_obj:
            dialogo.cargar_datos({
                "codigo":      familia_obj.codigo,
                "nombre":      familia_obj.nombre,
                "descripcion": familia_obj.descripcion,
                "orden":       familia_obj.orden,
            })

        if not dialogo.exec():
            return

        datos = dialogo.obtener_datos()

        try:
            if familia_obj:
                # Modo editar
                nuevo_orden = int(datos.get("orden", familia_obj.orden))
                if nuevo_orden != familia_obj.orden:
                    self._reordenar(familia_obj.codigo, nuevo_orden)
                else:
                    familia_obj.nombre      = datos["nombre"]
                    familia_obj.descripcion = datos["descripcion"]
                    familia_obj.orden       = nuevo_orden
                    self.repo.guardar()
            else:
                # Modo añadir
                nueva = Familia(
                    codigo=int(datos["codigo"]),
                    nombre=datos["nombre"],
                    descripcion=datos["descripcion"],
                    orden=int(datos.get("orden", 0)),
                )
                self.repo.añadir(nueva)

            self.cargar_datos()

        except Exception as e:
            logger.error("Error guardando familia: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")
            self.cargar_datos()  # resincronizar siempre

    def abrir_dialogo_add(self):
        self._abrir_dialogo_familia()

    def abrir_dialogo_editar(self):
        familia = self._obtener_familia_seleccionada()
        if familia:
            self._abrir_dialogo_familia(familia)

    # ------------------------------------------------------------------
    # Eliminar
    # ------------------------------------------------------------------

    def eliminar_familia(self):
        familia = self._obtener_familia_seleccionada()
        if not familia:
            return

        confirm = QMessageBox.question(
            self, "Confirmar",
            f"¿Eliminar la familia '{familia.nombre}'?"
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return

        try:
            self.repo.eliminar(familia)
            self.cargar_datos()
        except Exception as e:
            logger.error("Error eliminando familia: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")
            self.cargar_datos()  # resincronizar

    # ------------------------------------------------------------------
    # Reordenación
    # ------------------------------------------------------------------

    def _reordenar(self, codigo_editado: int, nuevo_orden: int):
        """Reordena todas las familias al cambiar el orden de una."""
        familias_list = list(self.familias.values())
        familias_list = [f for f in familias_list if f.codigo != codigo_editado]
        familias_list.sort(key=lambda x: x.orden)

        idx = max(0, nuevo_orden - 1)
        familias_list.insert(idx, self.familias[codigo_editado])

        for i, obj in enumerate(familias_list, start=1):
            obj.orden = i

        self.repo.guardar()

    # ------------------------------------------------------------------
    # Logo
    # ------------------------------------------------------------------

    def mostrar_logo(self):
        self.preview.clear()
        fila = self.tabla.currentRow()

        if fila < 0:
            self.preview.setText("Selecciona una familia")
            return

        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        familia = self.familias.get(codigo)

        if not familia or not getattr(familia, "logo", None):
            self.preview.setText("Sin logo asignado")
            return

        ruta = buscar_imagen(familia.logo, CARPETA_LOGOS_DO)
        if ruta:
            pix = QPixmap(ruta).scaled(
                140, 140,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.preview.setPixmap(pix)
        else:
            self.preview.setText("Archivo no encontrado")

    # ------------------------------------------------------------------
    # Helper interno
    # ------------------------------------------------------------------

    def _obtener_familia_seleccionada(self) -> Familia | None:
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona una familia primero.")
            return None
        codigo = self.tabla.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        familia = self.familias.get(codigo)
        if not familia:
            QMessageBox.warning(self, "Error", "No se encontró la familia seleccionada.")
        return familia