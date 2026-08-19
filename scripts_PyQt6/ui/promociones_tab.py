"""
ui/promociones_tab.py
----------------------
Pestana de gestion y generacion de hojas promocionales.
Reescrito desde cero para evitar problemas de codificacion en Windows.
"""

import logging
import os

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
    QListWidget, QListWidgetItem, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QLabel, QFileDialog
)
from PyQt6.QtCore import Qt

from scripts_PyQt6.models import Promocion, PromocionLinea
from scripts_PyQt6.bd.promocion_repo import PromocionRepo
from scripts_PyQt6.ui.dialogo_promocion import DialogoPromocion
from scripts_PyQt6.ui.dialogo_linea_promocion import DialogoLineaPromocion
from scripts_PyQt6.utils.calculos_promo import calcular_precio_nuevo, descripcion_promo

logger = logging.getLogger(__name__)


class PromocionesTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.repo = PromocionRepo(session)
        self.promocion_actual = None
        self._init_ui()
        self.cargar_promociones()

    def _init_ui(self):
        layout = QHBoxLayout(self)

        # Panel izquierdo
        panel_izq = QVBoxLayout()
        panel_izq.addWidget(QLabel("<b>Promociones</b>"))

        self.lista_promociones = QListWidget()
        self.lista_promociones.currentItemChanged.connect(self._on_promocion_seleccionada)
        panel_izq.addWidget(self.lista_promociones)

        self.btn_nueva = QPushButton("+ Nueva")
        self.btn_editar = QPushButton("Editar")
        self.btn_eliminar = QPushButton("Eliminar")
        self.btn_nueva.clicked.connect(self._nueva_promocion)
        self.btn_editar.clicked.connect(self._editar_promocion)
        self.btn_eliminar.clicked.connect(self._eliminar_promocion)
        panel_izq.addWidget(self.btn_nueva)
        panel_izq.addWidget(self.btn_editar)
        panel_izq.addWidget(self.btn_eliminar)

        izq_widget = QWidget()
        izq_widget.setLayout(panel_izq)
        izq_widget.setMaximumWidth(280)
        layout.addWidget(izq_widget)

        # Panel derecho
        panel_der = QVBoxLayout()

        self.lbl_titulo_promo = QLabel("Selecciona una promocion")
        self.lbl_titulo_promo.setStyleSheet(
            "font-size: 13px; font-weight: bold; color: #002060;")
        panel_der.addWidget(self.lbl_titulo_promo)

        self.tabla_lineas = QTableWidget()
        self.tabla_lineas.setColumnCount(5)
        self.tabla_lineas.setHorizontalHeaderLabels([
            "Codigo", "Descripcion", "P. Tarifa", "Promocion", "P. Nuevo"
        ])
        self.tabla_lineas.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch)
        self.tabla_lineas.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla_lineas.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla_lineas.horizontalHeader().setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla_lineas.horizontalHeader().setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents)
        self.tabla_lineas.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows)
        self.tabla_lineas.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)
        panel_der.addWidget(self.tabla_lineas)

        self.btn_add_prod    = QPushButton("+ Añadir producto")
        self.btn_editar_prod = QPushButton("Editar producto")
        self.btn_quitar_prod = QPushButton("Quitar producto")
        self.btn_generar     = QPushButton("Generar hoja promocional")
        self.btn_generar.setStyleSheet("font-weight: bold;")
        self.btn_add_prod.clicked.connect(self._aniadir_producto)
        self.btn_editar_prod.clicked.connect(self._editar_producto)
        self.btn_quitar_prod.clicked.connect(self._quitar_producto)
        self.btn_generar.clicked.connect(self._generar_hoja)

        botones_der = QHBoxLayout()
        botones_der.addWidget(self.btn_add_prod)
        botones_der.addWidget(self.btn_editar_prod)
        botones_der.addWidget(self.btn_quitar_prod)
        botones_der.addStretch()
        botones_der.addWidget(self.btn_generar)
        panel_der.addLayout(botones_der)

        self._set_panel_der_habilitado(False)

        der_widget = QWidget()
        der_widget.setLayout(panel_der)
        layout.addWidget(der_widget)

    def _set_panel_der_habilitado(self, habilitado):
        self.tabla_lineas.setEnabled(habilitado)
        self.btn_add_prod.setEnabled(habilitado)
        self.btn_editar_prod.setEnabled(habilitado)
        self.btn_quitar_prod.setEnabled(habilitado)
        self.btn_generar.setEnabled(habilitado)

    def cargar_promociones(self):
        self.lista_promociones.clear()
        for promo in self.repo.todas():
            texto = (f"#{promo.id:03d}  {promo.nombre}\n"
                     f"      {promo.fecha_inicio.strftime('%d/%m/%Y')} - "
                     f"{promo.fecha_fin.strftime('%d/%m/%Y')}")
            item = QListWidgetItem(texto)
            item.setData(Qt.ItemDataRole.UserRole, promo.id)
            self.lista_promociones.addItem(item)

    def _on_promocion_seleccionada(self, item):
        if not item:
            self.promocion_actual = None
            self._set_panel_der_habilitado(False)
            self.lbl_titulo_promo.setText("Selecciona una promocion")
            self.tabla_lineas.setRowCount(0)
            return

        id_promo = item.data(Qt.ItemDataRole.UserRole)
        self.promocion_actual = self.repo.por_id(id_promo)
        self._set_panel_der_habilitado(True)
        self._actualizar_tabla_lineas()
        self.lbl_titulo_promo.setText(
            f"#{self.promocion_actual.id:03d} - {self.promocion_actual.nombre}  "
            f"({self.promocion_actual.fecha_inicio.strftime('%d/%m/%Y')} - "
            f"{self.promocion_actual.fecha_fin.strftime('%d/%m/%Y')})"
        )

    def _actualizar_tabla_lineas(self):
        if not self.promocion_actual:
            return

        self.tabla_lineas.setSortingEnabled(False)
        self.tabla_lineas.setRowCount(0)

        for linea in self.promocion_actual.lineas:
            p = linea.producto
            tarifa = p.precio or 0.0
            p_nuevo = calcular_precio_nuevo(
                tipo=linea.tipo,
                precio_tarifa=tarifa,
                uds_compra=linea.uds_compra,
                uds_regalo=linea.uds_regalo,
                descuento_pct=linea.descuento_pct,
                precio_fijo=linea.precio_fijo,
            )
            desc_promo = descripcion_promo(
                tipo=linea.tipo,
                uds_compra=linea.uds_compra,
                uds_regalo=linea.uds_regalo,
                descuento_pct=linea.descuento_pct,
            )

            fila = self.tabla_lineas.rowCount()
            self.tabla_lineas.insertRow(fila)

            item_id = QTableWidgetItem(str(p.codigo))
            item_id.setData(Qt.ItemDataRole.UserRole, linea.id)
            self.tabla_lineas.setItem(fila, 0, item_id)
            self.tabla_lineas.setItem(fila, 1, QTableWidgetItem(p.nombre or ""))
            self.tabla_lineas.setItem(fila, 2, QTableWidgetItem(f"{tarifa:.2f} EUR"))
            self.tabla_lineas.setItem(fila, 3, QTableWidgetItem(desc_promo))
            self.tabla_lineas.setItem(fila, 4, QTableWidgetItem(
                f"{p_nuevo:.2f} EUR" if p_nuevo is not None else "-"))

        self.tabla_lineas.setSortingEnabled(True)

    # CRUD Promociones

    def _nueva_promocion(self):
        dlg = DialogoPromocion(self)
        if not dlg.exec():
            return
        datos = dlg.obtener_datos()
        try:
            nueva = Promocion(**datos)
            self.repo.aniadir(nueva)
            self.cargar_promociones()
        except Exception as e:
            logger.error("Error creando promocion: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo crear:\n{e}")

    def _editar_promocion(self):
        promo = self._promocion_seleccionada()
        if not promo:
            return
        dlg = DialogoPromocion(self)
        dlg.cargar_datos({
            "nombre":        promo.nombre,
            "fecha_inicio":  promo.fecha_inicio,
            "fecha_fin":     promo.fecha_fin,
            "observaciones": promo.observaciones,
        })
        if not dlg.exec():
            return
        datos = dlg.obtener_datos()
        try:
            promo.nombre = datos["nombre"]
            promo.fecha_inicio = datos["fecha_inicio"]
            promo.fecha_fin = datos["fecha_fin"]
            promo.observaciones = datos["observaciones"]
            self.repo.guardar()
            self.cargar_promociones()
        except Exception as e:
            logger.error("Error editando promocion: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")

    def _eliminar_promocion(self):
        promo = self._promocion_seleccionada()
        if not promo:
            return
        confirm = QMessageBox.question(
            self, "Confirmar",
            f"Eliminar la promocion '{promo.nombre}'?\n\n"
            "Se eliminaran tambien todos sus productos."
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        try:
            self.repo.eliminar(promo)
            self.promocion_actual = None
            self._set_panel_der_habilitado(False)
            self.tabla_lineas.setRowCount(0)
            self.lbl_titulo_promo.setText("Selecciona una promocion")
            self.cargar_promociones()
        except Exception as e:
            logger.error("Error eliminando promocion: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo eliminar:\n{e}")

    # CRUD Lineas

    def _aniadir_producto(self):
        if not self.promocion_actual:
            return
        dlg = DialogoLineaPromocion(self.session, self.promocion_actual.id, self)
        if not dlg.exec():
            return
        datos = dlg.obtener_datos()
        try:
            linea = PromocionLinea(
                promocion_id=self.promocion_actual.id,
                producto_id=datos["producto_id"],
                tipo=datos["tipo"],
                uds_compra=datos["uds_compra"],
                uds_regalo=datos["uds_regalo"],
                descuento_pct=datos["descuento_pct"],
                precio_fijo=datos["precio_fijo"],
            )
            self.repo.aniadir_linea(linea)
            self.session.refresh(self.promocion_actual)
            self._actualizar_tabla_lineas()
        except Exception as e:
            logger.error("Error aniadiendo producto: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo anadir:\n{e}")

    def _editar_producto(self):
        fila = self.tabla_lineas.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un producto primero.")
            return
        id_linea = self.tabla_lineas.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        linea = self.repo.linea_por_id(id_linea)
        if not linea:
            return
        dlg = DialogoLineaPromocion(
            self.session, self.promocion_actual.id, self,
            linea_editar=linea)
        if not dlg.exec():
            return
        datos = dlg.obtener_datos()
        try:
            linea.tipo          = datos["tipo"]
            linea.uds_compra    = datos["uds_compra"]
            linea.uds_regalo    = datos["uds_regalo"]
            linea.descuento_pct = datos["descuento_pct"]
            linea.precio_fijo   = datos["precio_fijo"]
            self.repo.guardar()
            self.session.refresh(self.promocion_actual)
            self._actualizar_tabla_lineas()
        except Exception as e:
            logger.error("Error editando linea: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo editar:\n{e}")

    def _quitar_producto(self):
        fila = self.tabla_lineas.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Aviso", "Selecciona un producto primero.")
            return
        id_linea = self.tabla_lineas.item(fila, 0).data(Qt.ItemDataRole.UserRole)
        linea = self.repo.linea_por_id(id_linea)
        if not linea:
            return
        confirm = QMessageBox.question(
            self, "Confirmar", "Quitar este producto de la promocion?"
        )
        if confirm != QMessageBox.StandardButton.Yes:
            return
        try:
            self.repo.eliminar_linea(linea)
            self.session.refresh(self.promocion_actual)
            self._actualizar_tabla_lineas()
        except Exception as e:
            logger.error("Error quitando producto: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo quitar:\n{e}")

    def _generar_hoja(self):
        if not self.promocion_actual:
            return
        if not self.promocion_actual.lineas:
            QMessageBox.warning(self, "Sin productos",
                                "Aniade al menos un producto antes de generar.")
            return

        ruta, _ = QFileDialog.getSaveFileName(
            self, "Guardar hoja promocional", "",
            "Presentacion PowerPoint (*.pptx)"
        )
        if not ruta:
            return
        if not ruta.lower().endswith(".pptx"):
            ruta += ".pptx"

        try:
            from scripts_PyQt6.MODULOS_1.generar_hoja_promo import generar_hoja_promocional
            from scripts_PyQt6.utils.imagenes import cargar_imagenes_desde_carpeta
            from scripts_PyQt6.config_rutas_APG import ruta_imagenes

            imagenes = cargar_imagenes_desde_carpeta(ruta_imagenes)
            generar_hoja_promocional(self.promocion_actual, imagenes, ruta)

            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout
            dlg = QDialog(self)
            dlg.setWindowTitle("Hoja generada")
            lay = QVBoxLayout(dlg)
            lay.addWidget(QLabel(f"Hoja promocional generada correctamente.\n\n"
                                 f"Archivo: {os.path.basename(ruta)}"))
            btns = QHBoxLayout()
            btn_abrir  = QPushButton("Abrir PPTX")
            btn_pdf    = QPushButton("Exportar a PDF")
            btn_cerrar = QPushButton("Cerrar")
            btns.addWidget(btn_abrir)
            btns.addWidget(btn_pdf)
            btns.addWidget(btn_cerrar)
            lay.addLayout(btns)

            def abrir():
                os.startfile(ruta)

            def exportar_pdf():
                from scripts_PyQt6.utils.pdf_exporter import convertir_a_pdf
                btn_pdf.setEnabled(False)
                btn_pdf.setText("Convirtiendo...")
                dlg.repaint()
                try:
                    ruta_pdf = convertir_a_pdf(ruta)
                    btn_pdf.setText("Exportar a PDF")
                    btn_pdf.setEnabled(True)
                    reply = QMessageBox.question(dlg, "PDF generado",
                                                 "Abrir el PDF ahora?")
                    if reply == QMessageBox.StandardButton.Yes:
                        os.startfile(ruta_pdf)
                except Exception as ex:
                    btn_pdf.setText("Exportar a PDF")
                    btn_pdf.setEnabled(True)
                    QMessageBox.critical(dlg, "Error", str(ex))

            btn_abrir.clicked.connect(abrir)
            btn_pdf.clicked.connect(exportar_pdf)
            btn_cerrar.clicked.connect(dlg.accept)
            dlg.exec()

        except Exception as e:
            logger.error("Error generando hoja: %s", e)
            QMessageBox.critical(self, "Error", f"No se pudo generar:\n{e}")

    def _promocion_seleccionada(self):
        if not self.promocion_actual:
            QMessageBox.warning(self, "Aviso", "Selecciona una promocion primero.")
        return self.promocion_actual
