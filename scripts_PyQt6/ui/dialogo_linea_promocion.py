"""
ui/dialogo_linea_promocion.py
Dialogo para anadir o editar un producto en una promocion.
"""

from PyQt6.QtWidgets import (
    QComboBox, QDoubleSpinBox, QSpinBox, QLabel,
    QStackedWidget, QWidget, QFormLayout, QMessageBox
)
from PyQt6.QtCore import Qt

from .dialogo_base import DialogoBase
from scripts_PyQt6.utils.calculos_promo import calcular_precio_nuevo


class DialogoLineaPromocion(DialogoBase):
    def __init__(self, session, promocion_id, parent=None, linea_editar=None):
        titulo = "Editar producto en promocion" if linea_editar else "Anadir producto a promocion"
        super().__init__(titulo, parent)
        self.session = session
        self.promocion_id = promocion_id
        self.linea_editar = linea_editar
        self._precio_tarifa = 0.0
        self._construir_campos()
        self._cargar_productos()
        if linea_editar:
            self._cargar_linea(linea_editar)

    def _construir_campos(self):
        # Producto
        self.combo_producto = QComboBox()
        self.combo_producto.setEditable(True)
        self.combo_producto.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.combo_producto.completer().setCaseSensitivity(
            Qt.CaseSensitivity.CaseInsensitive)
        self.combo_producto.currentIndexChanged.connect(self._on_producto_cambiado)
        self.form.addRow("Producto *:", self.combo_producto)

        # Precio tarifa informativo
        self.lbl_tarifa = QLabel("-")
        self.lbl_tarifa.setStyleSheet("color: #555; font-style: italic;")
        self.form.addRow("Precio tarifa:", self.lbl_tarifa)

        # Tipo
        self.combo_tipo = QComboBox()
        self.combo_tipo.addItems([
            "Unidades (X + Y)",
            "Descuento (%)",
            "Precio fijo"
        ])
        self.combo_tipo.currentIndexChanged.connect(self._on_tipo_cambiado)
        self.form.addRow("Tipo *:", self.combo_tipo)

        # Stack de campos dinamicos
        self.stack = QStackedWidget()
        self.form.addRow(self.stack)

        # Panel unidades
        panel_uds = QWidget()
        lay_uds = QFormLayout(panel_uds)
        self.spin_uds_compra = QSpinBox()
        self.spin_uds_compra.setRange(1, 9999)
        self.spin_uds_compra.setValue(5)
        self.spin_uds_compra.valueChanged.connect(self._actualizar_precio_nuevo)
        lay_uds.addRow("Compra (X):", self.spin_uds_compra)
        self.spin_uds_regalo = QSpinBox()
        self.spin_uds_regalo.setRange(1, 9999)
        self.spin_uds_regalo.setValue(1)
        self.spin_uds_regalo.valueChanged.connect(self._actualizar_precio_nuevo)
        lay_uds.addRow("Regalo (Y):", self.spin_uds_regalo)
        self.stack.addWidget(panel_uds)

        # Panel descuento
        panel_dto = QWidget()
        lay_dto = QFormLayout(panel_dto)
        self.spin_descuento = QDoubleSpinBox()
        self.spin_descuento.setRange(0.01, 99.99)
        self.spin_descuento.setDecimals(2)
        self.spin_descuento.setSuffix(" %")
        self.spin_descuento.setValue(10.0)
        self.spin_descuento.valueChanged.connect(self._actualizar_precio_nuevo)
        lay_dto.addRow("Descuento:", self.spin_descuento)
        self.stack.addWidget(panel_dto)

        # Panel precio fijo
        panel_pf = QWidget()
        lay_pf = QFormLayout(panel_pf)
        self.spin_precio_fijo = QDoubleSpinBox()
        self.spin_precio_fijo.setRange(0.01, 99999.99)
        self.spin_precio_fijo.setDecimals(2)
        self.spin_precio_fijo.setSuffix(" EUR")
        self.spin_precio_fijo.valueChanged.connect(self._actualizar_precio_nuevo)
        lay_pf.addRow("Precio fijo:", self.spin_precio_fijo)
        self.stack.addWidget(panel_pf)

        # Precio nuevo calculado
        self.lbl_precio_nuevo = QLabel("-")
        self.lbl_precio_nuevo.setStyleSheet(
            "color: #2e7d32; font-weight: bold; font-size: 13px;")
        self.form.addRow("Precio nuevo:", self.lbl_precio_nuevo)

    def _cargar_productos(self):
        from scripts_PyQt6.models import Producto, PromocionLinea

        # En modo edicion incluir el producto actual, en modo add excluir los ya añadidos
        if self.linea_editar:
            ya_en_promo = set()
        else:
            ya_en_promo = {
                pl.producto_id
                for pl in self.session.query(PromocionLinea)
                                      .filter_by(promocion_id=self.promocion_id).all()
            }

        self.combo_producto.addItem("-- Seleccionar producto --", None)
        for p in self.session.query(Producto).order_by(Producto.nombre).all():
            if p.codigo not in ya_en_promo:
                self.combo_producto.addItem(
                    f"{p.codigo} - {p.nombre}", (p.codigo, p.precio or 0.0))

    def _cargar_linea(self, linea):
        """Rellena el dialogo con los datos de una linea existente para editar."""
        # Seleccionar el producto
        for i in range(self.combo_producto.count()):
            data = self.combo_producto.itemData(i)
            if data and data[0] == linea.producto_id:
                self.combo_producto.setCurrentIndex(i)
                break
        self.combo_producto.setEnabled(False)  # no se puede cambiar el producto

        # Tipo
        tipos = ["unidades", "descuento", "precio_fijo"]
        if linea.tipo in tipos:
            self.combo_tipo.setCurrentIndex(tipos.index(linea.tipo))
            self.stack.setCurrentIndex(tipos.index(linea.tipo))

        # Valores
        if linea.tipo == "unidades":
            self.spin_uds_compra.setValue(linea.uds_compra or 1)
            self.spin_uds_regalo.setValue(linea.uds_regalo or 1)
        elif linea.tipo == "descuento":
            self.spin_descuento.setValue(linea.descuento_pct or 10.0)
        elif linea.tipo == "precio_fijo":
            self.spin_precio_fijo.setValue(linea.precio_fijo or 0.01)

        self._actualizar_precio_nuevo()

    def _on_producto_cambiado(self):
        data = self.combo_producto.currentData()
        if data:
            _, precio = data
            self._precio_tarifa = precio
            self.lbl_tarifa.setText(f"{precio:.2f} EUR")
        else:
            self._precio_tarifa = 0.0
            self.lbl_tarifa.setText("-")
        self._actualizar_precio_nuevo()

    def _on_tipo_cambiado(self, idx):
        self.stack.setCurrentIndex(idx)
        self._actualizar_precio_nuevo()

    def _actualizar_precio_nuevo(self):
        tipo = self._tipo_actual()
        precio = calcular_precio_nuevo(
            tipo=tipo,
            precio_tarifa=self._precio_tarifa,
            uds_compra=self.spin_uds_compra.value(),
            uds_regalo=self.spin_uds_regalo.value(),
            descuento_pct=self.spin_descuento.value(),
            precio_fijo=self.spin_precio_fijo.value(),
        )
        if precio is not None and self._precio_tarifa > 0:
            self.lbl_precio_nuevo.setText(f"{precio:.2f} EUR")
        else:
            self.lbl_precio_nuevo.setText("-")

    def _tipo_actual(self):
        tipos = ["unidades", "descuento", "precio_fijo"]
        return tipos[self.combo_tipo.currentIndex()]

    def validar_y_guardar(self):
        if self.combo_producto.currentData() is None:
            QMessageBox.warning(self, "Campo obligatorio", "Selecciona un producto.")
            return
        self.accept()

    def cargar_datos(self, datos):
        pass

    def obtener_datos(self):
        data = self.combo_producto.currentData()
        codigo, _ = data
        tipo = self._tipo_actual()
        return {
            "producto_id":   codigo,
            "tipo":          tipo,
            "uds_compra":    self.spin_uds_compra.value() if tipo == "unidades" else None,
            "uds_regalo":    self.spin_uds_regalo.value() if tipo == "unidades" else None,
            "descuento_pct": self.spin_descuento.value()  if tipo == "descuento" else None,
            "precio_fijo":   self.spin_precio_fijo.value() if tipo == "precio_fijo" else None,
        }
