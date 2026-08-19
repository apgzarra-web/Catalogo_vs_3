"""
ui/dialogo_tarifa.py
---------------------
Dialogo de opciones para generar la tarifa de precios.
Igual que dialogo_catalogo_bd pero con opciones adicionales
para incluir P.M.E. y margen (columnas confidenciales).
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
    QCheckBox, QFileDialog, QListWidget, QListWidgetItem,
    QGroupBox, QFormLayout, QLineEdit
)
from PyQt6.QtCore import Qt

from scripts_PyQt6.utils.filtros import filtrar_por_territorio
from scripts_PyQt6.ui.widgets.buscador_lista import BuscadorLista


class DialogoTarifa(QDialog):
    def __init__(self, familias, proveedores, denominaciones, productos, parent=None):
        super().__init__(parent)
        self.productos_base = productos
        self.setWindowTitle("Opciones de Tarifa")
        self.setMinimumWidth(620)

        layout = QVBoxLayout(self)

        layout.addWidget(self._crear_seccion_proveedores(proveedores))
        layout.addWidget(self._crear_seccion_familias(familias))
        layout.addWidget(self._crear_seccion_territorio())
        layout.addWidget(self._crear_seccion_opciones())
        layout.addWidget(self._crear_seccion_salida())
        layout.addLayout(self._crear_botones())

    # Secciones UI

    def _crear_lista_checkeable(self, datos: dict) -> QListWidget:
        lista = QListWidget()
        lista.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        for codigo, info in datos.items():
            item = QListWidgetItem(f"{codigo} - {info.get('nombre', '')}")
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, codigo)
            lista.addItem(item)
        return lista

    def _crear_seccion_proveedores(self, proveedores: dict) -> QGroupBox:
        box = QGroupBox("Proveedores")
        lay = QVBoxLayout(box)
        self.lista_proveedores = self._crear_lista_checkeable(proveedores)
        self.buscador_proveedores = BuscadorLista(
            self.lista_proveedores, placeholder="Buscar proveedor...")
        lay.addWidget(self.buscador_proveedores)
        lay.addWidget(self.lista_proveedores)
        return box

    def _crear_seccion_familias(self, familias: dict) -> QGroupBox:
        box = QGroupBox("Familias")
        lay = QVBoxLayout(box)
        self.lista_familias = self._crear_lista_checkeable(familias)
        self.buscador_familias = BuscadorLista(
            self.lista_familias, placeholder="Buscar familia...")
        lay.addWidget(self.buscador_familias)
        lay.addWidget(self.lista_familias)
        return box

    def _crear_seccion_territorio(self) -> QGroupBox:
        box = QGroupBox("Filtro Territorial")
        lay = QHBoxLayout(box)
        self.chk_asturias = QCheckBox("Solo Asturias (AS)")
        self.chk_leon     = QCheckBox("Solo Leon (LE)")
        lay.addWidget(self.chk_asturias)
        lay.addWidget(self.chk_leon)
        return box

    def _crear_seccion_opciones(self) -> QGroupBox:
        box = QGroupBox("Opciones de contenido")
        lay = QVBoxLayout(box)

        self.chk_pme    = QCheckBox(
            "Incluir P.M.E. (precio compra) — CONFIDENCIAL, solo para uso interno")
        self.chk_margen = QCheckBox(
            "Incluir Margen % sobre precio con promocion — CONFIDENCIAL")
        self.chk_margen.setEnabled(False)  # solo activo si PME esta marcado

        self.chk_pme.stateChanged.connect(
            lambda s: self.chk_margen.setEnabled(s == 2))

        lay.addWidget(self.chk_pme)
        lay.addWidget(self.chk_margen)
        return box

    def _crear_seccion_salida(self) -> QGroupBox:
        box = QGroupBox("Archivo de salida")
        lay = QFormLayout(box)
        self.input_salida = QLineEdit()
        btn_examinar = QPushButton("Examinar...")
        btn_examinar.clicked.connect(self._seleccionar_salida)
        fila = QHBoxLayout()
        fila.addWidget(self.input_salida)
        fila.addWidget(btn_examinar)
        lay.addRow("Guardar como:", fila)
        return box

    def _crear_botones(self) -> QHBoxLayout:
        fila = QHBoxLayout()
        btn_ok     = QPushButton("Generar")
        btn_cancel = QPushButton("Cancelar")
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        fila.addWidget(btn_ok)
        fila.addWidget(btn_cancel)
        return fila

    def _seleccionar_salida(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar tarifa como", "",
            "Libro Excel (*.xlsx)"
        )
        if ruta:
            if not ruta.lower().endswith(".xlsx"):
                ruta += ".xlsx"
            self.input_salida.setText(ruta)

    def _obtener_checks(self, lista_widget: QListWidget) -> list[str]:
        return [
            str(lista_widget.item(i).data(Qt.ItemDataRole.UserRole)).strip()
            for i in range(lista_widget.count())
            if lista_widget.item(i).checkState() == Qt.CheckState.Checked
        ]

    def _filtrar_productos(self) -> list:
        prov_sel = self._obtener_checks(self.lista_proveedores)
        fam_sel  = self._obtener_checks(self.lista_familias)

        resultado = self.productos_base

        if prov_sel:
            resultado = [p for p in resultado
                         if str(p.get("proveedor_id", "")).strip() in prov_sel]
        if fam_sel:
            resultado = [p for p in resultado
                         if str(p.get("familia_id", "")).strip() in fam_sel]

        resultado = filtrar_por_territorio(
            resultado,
            asturias=self.chk_asturias.isChecked(),
            leon=self.chk_leon.isChecked(),
        )

        # Solo productos con precio
        resultado = [p for p in resultado if p.get("precio") and p["precio"] > 0]

        return resultado

    def obtener_opciones(self) -> dict:
        return {
            "productos_filtrados": self._filtrar_productos(),
            "incluir_pme":         self.chk_pme.isChecked(),
            "incluir_margen":      self.chk_margen.isChecked(),
            "ruta_salida":         self.input_salida.text().strip(),
        }