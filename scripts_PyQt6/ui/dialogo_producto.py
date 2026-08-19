"""
ui/dialogo_producto.py
----------------------
Diálogo completo para añadir y editar Productos.
Hereda de DialogoBase.
"""

from PyQt6.QtWidgets import (
    QLineEdit, QCheckBox, QVBoxLayout, QMessageBox,
    QComboBox, QDoubleSpinBox, QSpinBox
)
from .dialogo_base import DialogoBase


class DialogoProducto(DialogoBase):
    def __init__(self, session, parent=None):
        super().__init__("Ficha de Producto", parent)
        self.session = session
        self._construir_campos()
        self._cargar_desplegables()

    def _construir_campos(self):
        self.input_codigo = QLineEdit()
        self.input_codigo.setPlaceholderText("Ej: 7001")
        self.form.addRow("Código *:", self.input_codigo)

        self.input_nombre = QLineEdit()
        self.input_nombre.setPlaceholderText("Descripción del producto")
        self.form.addRow("Nombre *:", self.input_nombre)

        self.combo_proveedor = QComboBox()
        self.form.addRow("Proveedor *:", self.combo_proveedor)

        self.combo_familia = QComboBox()
        self.form.addRow("Familia *:", self.combo_familia)

        self.combo_denominacion = QComboBox()
        self.form.addRow("Denominación:", self.combo_denominacion)

        self.combo_hoja = QComboBox()
        self.form.addRow("Hoja:", self.combo_hoja)

        self.input_precio = QDoubleSpinBox()
        self.input_precio.setRange(0.0, 99999.99)
        self.input_precio.setDecimals(2)
        self.input_precio.setSuffix(" €")
        self.form.addRow("Precio:", self.input_precio)

        self.input_unidades = QSpinBox()
        self.input_unidades.setRange(0, 9999)
        self.form.addRow("Unidades:", self.input_unidades)

        self.input_promocion = QSpinBox()
        self.input_promocion.setRange(0, 9999)
        self.form.addRow("Promoción:", self.input_promocion)

        self.input_sin_cargo = QSpinBox()
        self.input_sin_cargo.setRange(0, 9999)
        self.form.addRow("Sin cargo:", self.input_sin_cargo)

        self.check_ast = QCheckBox("Asturias (AS)")
        self.check_leo = QCheckBox("León (LE)")
        zona_layout = QVBoxLayout()
        zona_layout.addWidget(self.check_ast)
        zona_layout.addWidget(self.check_leo)
        self.form.addRow("Zonas:", zona_layout)

        self.input_web = QLineEdit()
        self.input_web.setPlaceholderText("https://...")
        self.form.addRow("Enlace web:", self.input_web)

    def _cargar_desplegables(self):
        from scripts_PyQt6.models import Proveedor, Familia, Denominacion, Hoja

        self.combo_proveedor.addItem("-- Seleccionar --", None)
        for p in self.session.query(Proveedor).order_by(Proveedor.nombre).all():
            self.combo_proveedor.addItem(f"{p.codigo} — {p.nombre}", p.codigo)

        self.combo_familia.addItem("-- Seleccionar --", None)
        for f in self.session.query(Familia).order_by(Familia.orden).all():
            self.combo_familia.addItem(f"{f.codigo} — {f.nombre}", f.codigo)

        self.combo_denominacion.addItem("-- Ninguna --", None)
        for d in self.session.query(Denominacion).order_by(Denominacion.nombre).all():
            self.combo_denominacion.addItem(f"{d.codigo} — {d.nombre}", d.codigo)

        self.combo_hoja.addItem("-- Sin asignar --", None)
        for h in self.session.query(Hoja).order_by(Hoja.orden).all():
            self.combo_hoja.addItem(h.nombre, h.nombre)

    def _seleccionar_combo(self, combo: QComboBox, valor):
        for i in range(combo.count()):
            if combo.itemData(i) == valor:
                combo.setCurrentIndex(i)
                return

    def validar_y_guardar(self):
        if not self.input_codigo.text().strip():
            QMessageBox.warning(self, "Campo obligatorio", "El Código es obligatorio.")
            return
        if not self.input_nombre.text().strip():
            QMessageBox.warning(self, "Campo obligatorio", "El Nombre es obligatorio.")
            return
        if self.combo_proveedor.currentData() is None:
            QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar un Proveedor.")
            return
        if self.combo_familia.currentData() is None:
            QMessageBox.warning(self, "Campo obligatorio", "Debe seleccionar una Familia.")
            return

        # Validar duplicado solo en modo añadir (cuando el código está habilitado)
        if self.input_codigo.isEnabled():
            try:
                codigo_int = int(self.input_codigo.text().strip())
            except ValueError:
                QMessageBox.warning(self, "Código inválido", "El código debe ser un número entero.")
                return

            from scripts_PyQt6.models import Producto
            existente = self.session.query(Producto).filter_by(codigo=codigo_int).first()
            if existente:
                QMessageBox.warning(
                    self, "Código duplicado",
                    f"Ya existe un producto con el código <b>{codigo_int}</b>.<br><br>"
                    f"Elige un código diferente."
                )
                self.input_codigo.setFocus()
                self.input_codigo.selectAll()
                return

        self.accept()

    def cargar_datos(self, datos: dict):
        self.input_codigo.setText(str(datos.get("codigo", "")))
        self.input_codigo.setEnabled(False)
        self.input_nombre.setText(datos.get("nombre", "") or "")
        self.input_web.setText(datos.get("metadata_url", "") or "")
        self.input_precio.setValue(float(datos.get("precio", 0.0) or 0.0))
        self.input_unidades.setValue(int(datos.get("unidades", 0) or 0))
        self.input_promocion.setValue(int(datos.get("promocion", 0) or 0))
        self.input_sin_cargo.setValue(int(datos.get("sin_cargo", 0) or 0))

        from scripts_PyQt6.utils.filtros import tiene_filtro
        filtros = datos.get("filtros", "") or ""
        self.check_ast.setChecked(tiene_filtro(filtros, "AS"))
        self.check_leo.setChecked(tiene_filtro(filtros, "LE"))

        self._seleccionar_combo(self.combo_proveedor, datos.get("proveedor_id"))
        self._seleccionar_combo(self.combo_familia,   datos.get("familia_id"))
        self._seleccionar_combo(self.combo_denominacion, datos.get("denominacion_id"))

        hoja_nombre = datos.get("hoja", "") or ""
        idx = self.combo_hoja.findData(hoja_nombre)
        if idx >= 0:
            self.combo_hoja.setCurrentIndex(idx)

    def obtener_datos(self) -> dict:
        from scripts_PyQt6.utils.filtros import dict_a_filtros
        return {
            "codigo":          self.input_codigo.text().strip(),
            "nombre":          self.input_nombre.text().strip(),
            "proveedor_id":    self.combo_proveedor.currentData(),
            "familia_id":      self.combo_familia.currentData(),
            "denominacion_id": self.combo_denominacion.currentData(),
            "hoja":            self.combo_hoja.currentData(),
            "precio":          self.input_precio.value(),
            "unidades":        self.input_unidades.value() or None,
            "promocion":       self.input_promocion.value() or None,
            "sin_cargo":       self.input_sin_cargo.value() or None,
            "filtros":         dict_a_filtros({
                                   "asturias": self.check_ast.isChecked(),
                                   "leon":     self.check_leo.isChecked(),
                               }),
            "metadata_url":    self.input_web.text().strip(),
        }