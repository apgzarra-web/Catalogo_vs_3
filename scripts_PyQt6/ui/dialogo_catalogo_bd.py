"""
ui/dialogo_catalogo_bd.py
--------------------------
Diálogo de opciones para generar el catálogo.

Cambios respecto a la versión anterior:
  - Filtro de proveedores ahora se aplica (antes se calculaba y se ignoraba)
  - Filtro de denominaciones ahora se aplica (antes igual)
  - Bug "AS" in string corregido → usa utils/filtros.filtrar_por_territorio
  - __init__ separado en helpers _crear_seccion_*
  - Patrón lista checkeable extraído a _crear_lista_checkeable
  - obtener_opciones separado en _filtrar_productos y obtener_opciones
  - prints de debug eliminados
  - Helper _obtener_checks extraído como método
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QCheckBox, QFileDialog, QListWidget, QListWidgetItem,
    QGroupBox, QFormLayout, QLineEdit
)
from PyQt6.QtCore import Qt

from scripts_PyQt6.utils.filtros import filtrar_por_territorio
from scripts_PyQt6.ui.widgets.buscador_lista import BuscadorLista


class DialogoCatalogo(QDialog):
    def __init__(self, familias, proveedores, denominaciones, productos, parent=None):
        super().__init__(parent)
        self.productos_base = productos
        self.setWindowTitle("Opciones de Catálogo")
        self.setMinimumWidth(1050) # Ampliamos un poco más para las 3 columnas holgadas
        self.setMinimumHeight(650)

        layout = QVBoxLayout(self)

        # --- SECCIÓN SUPERIOR: 3 Columnas en paralelo ---
        columnas_superiores = QHBoxLayout()
        columnas_superiores.addWidget(self._crear_seccion_proveedores(proveedores), 1)
        columnas_superiores.addWidget(self._crear_seccion_familias(familias), 1)
        columnas_superiores.addWidget(self._crear_seccion_denominaciones(denominaciones), 1)
        
        layout.addLayout(columnas_superiores)

        # --- SECCIONES INFERIORES ---
        layout.addWidget(self._crear_seccion_territorio())
        layout.addWidget(self._crear_seccion_opciones())
        layout.addWidget(self._crear_seccion_salida())
        layout.addLayout(self._crear_botones())

    # ------------------------------------------------------------------
    # Secciones de UI
    # ------------------------------------------------------------------

    def _crear_lista_checkeable(self, datos: dict) -> QListWidget:
        """Helper compartido para las tres listas de filtro."""
        lista = QListWidget()
        lista.setMinimumHeight(130)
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

    def _crear_seccion_denominaciones(self, denominaciones: dict) -> QGroupBox:
        box = QGroupBox("Denominaciones de Origen")
        lay = QVBoxLayout(box)
        self.lista_do = self._crear_lista_checkeable(denominaciones)
        self.buscador_do = BuscadorLista(
            self.lista_do, placeholder="Buscar denominación...")
        lay.addWidget(self.buscador_do)
        lay.addWidget(self.lista_do)
        return box

    def _crear_seccion_territorio(self) -> QGroupBox:
        box = QGroupBox("Filtro Territorial")
        lay = QHBoxLayout(box)
        self.chk_asturias = QCheckBox("Solo Asturias (AS)")
        self.chk_leon     = QCheckBox("Solo León (LE)")
        lay.addWidget(self.chk_asturias)
        lay.addWidget(self.chk_leon)
        return box

    def _crear_seccion_opciones(self) -> QGroupBox:
        box = QGroupBox("Opciones de contenido")
        lay = QVBoxLayout(box)

        self.chk_imagenes   = QCheckBox("Incluir imágenes")
        self.chk_sin_imagen = QCheckBox("Incluir productos sin imagen")
        self.chk_precios    = QCheckBox("Incluir precios")
        self.chk_promos     = QCheckBox("Incluir promociones")

        self.chk_imagenes.setChecked(True)
        self.chk_sin_imagen.setChecked(True)
        self.chk_precios.setChecked(True)
        self.chk_promos.setChecked(True)

        for chk in [self.chk_imagenes, self.chk_sin_imagen, self.chk_precios, self.chk_promos]:
            lay.addWidget(chk)
        return box

    def _crear_seccion_salida(self) -> QGroupBox:
        box = QGroupBox("Archivo de salida")
        lay = QFormLayout(box)

        self.input_salida = QLineEdit()
        btn_examinar = QPushButton("Examinar…")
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

    # ------------------------------------------------------------------
    # Selección de archivo de salida
    # ------------------------------------------------------------------

    def _seleccionar_salida(self):
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar catálogo como", "",
            "Presentación PowerPoint (*.pptx)"
        )
        if ruta:
            if not ruta.lower().endswith(".pptx"):
                ruta += ".pptx"
            self.input_salida.setText(ruta)

    # ------------------------------------------------------------------
    # Obtención de checks
    # ------------------------------------------------------------------

    def _obtener_checks(self, lista_widget: QListWidget) -> list[str]:
        """Devuelve los códigos de los items marcados en una lista."""
        return [
            str(lista_widget.item(i).data(Qt.ItemDataRole.UserRole)).strip()
            for i in range(lista_widget.count())
            if lista_widget.item(i).checkState() == Qt.CheckState.Checked
        ]

    # ------------------------------------------------------------------
    # Filtrado de productos
    # ------------------------------------------------------------------

    def _filtrar_productos(self) -> list:
        prov_sel = self._obtener_checks(self.lista_proveedores)
        fam_sel  = self._obtener_checks(self.lista_familias)
        do_sel   = self._obtener_checks(self.lista_do)

        resultado = self.productos_base

        # Filtro por proveedor
        if prov_sel:
            resultado = [
                p for p in resultado
                if str(p.get("proveedor_id", "")).strip() in prov_sel
            ]

        # Filtro por familia
        if fam_sel:
            resultado = [
                p for p in resultado
                if str(p.get("familia_id", "")).strip() in fam_sel
            ]

        # Filtro por denominación
        if do_sel:
            resultado = [
                p for p in resultado
                if str(p.get("denominacion_id", "")).strip() in do_sel
            ]

        # Filtro territorial — usa utils/filtros (corrige bug "AS" in string)
        resultado = filtrar_por_territorio(
            resultado,
            asturias=self.chk_asturias.isChecked(),
            leon=self.chk_leon.isChecked(),
        )

        return resultado

    # ------------------------------------------------------------------
    # Obtener opciones finales
    # ------------------------------------------------------------------

    def obtener_opciones(self) -> dict:
        return {
            "productos_filtrados":      self._filtrar_productos(),
            "proveedores_seleccionados": self._obtener_checks(self.lista_proveedores),
            "incluir_imagenes":         self.chk_imagenes.isChecked(),
            "incluir_sin_imagen":       self.chk_sin_imagen.isChecked(),
            "incluir_precios":          self.chk_precios.isChecked(),
            "incluir_promos":           self.chk_promos.isChecked(),
            "incluir_titulo":           True,
            "ruta_salida":              self.input_salida.text().strip(),
        }