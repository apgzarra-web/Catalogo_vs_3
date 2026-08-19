"""
ui/tarifa_tab.py
-----------------
Pestana para generar la tarifa de precios en Excel y PDF.
Mismo dialogo de opciones que el catalogo.
"""

import logging
import os

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QTextEdit,
    QProgressBar, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QCoreApplication

from scripts_PyQt6.ui.dialogo_tarifa import DialogoTarifa
from scripts_PyQt6.config_rutas_APG import ruta_imagenes
from scripts_PyQt6.models import Producto, Proveedor, Familia, Denominacion, Hoja

logger = logging.getLogger(__name__)


class TarifaWorker(QThread):
    signal_log       = pyqtSignal(str)
    signal_finalizado = pyqtSignal(dict)

    def __init__(self, opciones):
        super().__init__()
        self.opciones = opciones

    def run(self):
        try:
            from scripts_PyQt6.MODULOS_1.generar_tarifa_excel import generar_tarifa_excel
            generar_tarifa_excel(
                productos        = self.opciones["productos"],
                hojas_config     = self.opciones["hojas_config"],
                datos_proveedores= self.opciones["datos_proveedores"],
                ruta_salida      = self.opciones["ruta_salida"],
                opciones         = self.opciones,
            )
            resultado = {
                "ok":          True,
                "ruta_salida": self.opciones["ruta_salida"],
            }
        except Exception as e:
            import traceback
            resultado = {"ok": False, "error": str(e) + "\n" + traceback.format_exc()}

        self.signal_finalizado.emit(resultado)


class TarifaTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.worker  = None
        self._init_ui()

        if QCoreApplication.instance():
            QCoreApplication.instance().aboutToQuit.connect(self._stop_worker)

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Botón principal de acción (estilo unificado con Catálogo)
        self.btn_generar = QPushButton("📊 Generar Tarifa")
        self.btn_generar.setFixedHeight(45)
        self.btn_generar.setStyleSheet(
            "QPushButton { font-weight: bold; font-size: 14px; background-color: #f0f0f0; border: 1px solid #ccc; border-radius: 4px; }"
            "QPushButton:hover { background-color: #e4e4e4; }"
        )
        self.btn_generar.clicked.connect(self.abrir_dialogo)
        layout.addWidget(self.btn_generar)

        # Barra de progreso
        self.progreso = QProgressBar()
        self.progreso.setValue(0)
        self.progreso.setVisible(False)
        layout.addWidget(self.progreso)

        # Consola de registro (Logs)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(200)
        self.log.setStyleSheet("background-color: #fafafa; border: 1px solid #ddd; font-family: Consolas, monospace;")
        layout.addWidget(self.log)

    def _consultar_datos_bd(self) -> dict:
        proveedores_raw    = self.session.query(Proveedor).all()
        familias_raw       = self.session.query(Familia).all()
        denominaciones_raw = self.session.query(Denominacion).all()
        productos_raw      = self.session.query(Producto).all()
        hojas_ordenadas    = self.session.query(Hoja).order_by(Hoja.orden.asc()).all()

        familias_orden = {str(f.codigo): f.orden for f in familias_raw}

        return {
            "familias":      {str(f.codigo): {"nombre": f.nombre} for f in familias_raw},
            "proveedores":   {str(p.codigo): {"nombre": p.nombre} for p in proveedores_raw},
            "denominaciones":{str(d.codigo): {"nombre": d.nombre} for d in denominaciones_raw},
            "productos": [
                {
                    "codigo":        str(p.codigo),
                    "descripcion":   p.nombre,
                    "proveedor_id":  str(p.proveedor_id),
                    "familia_id":    str(p.familia_id),
                    "precio":        p.precio,
                    "precio_compra": p.precio_compra,
                    "unidades":      p.unidades,
                    "promocion":     p.promocion,
                    "sin_cargo":     p.sin_cargo,
                    "filtros":       p.filtros or "",
                    "hoja":          p.hoja or "SIN ASIGNAR",
                    "familia_orden": familias_orden.get(str(p.familia_id), 999),
                }
                for p in productos_raw
            ],
            "proveedores_worker": {
                str(p.codigo): {"nombre": p.nombre}
                for p in proveedores_raw
            },
            "hojas_config":   hojas_ordenadas,
        }

    def abrir_dialogo(self):
        datos_bd = self._consultar_datos_bd()

        dlg = DialogoTarifa(
            datos_bd["familias"],
            datos_bd["proveedores"],
            datos_bd["denominaciones"],
            datos_bd["productos"],
            self,
        )

        if dlg.exec() != QDialog.DialogCode.Accepted:
            return

        opciones = dlg.obtener_opciones()

        if not opciones["ruta_salida"]:
            QMessageBox.warning(self, "Ruta no valida",
                                "Debes seleccionar un archivo de salida.")
            return

        # Preparar productos filtrados
        productos_filtrados = opciones.pop("productos_filtrados")
        opciones["productos"]         = productos_filtrados
        opciones["hojas_config"]      = datos_bd["hojas_config"]
        opciones["datos_proveedores"] = datos_bd["proveedores_worker"]

        self.iniciar_generacion(opciones)

    def iniciar_generacion(self, opciones):
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "En curso", "Ya hay una tarifa generandose.")
            return

        self.log.clear()
        self.progreso.setVisible(True)
        self.progreso.setRange(0, 0)  # indeterminado
        self.btn_generar.setEnabled(False)

        self.worker = TarifaWorker(opciones)
        self.worker.signal_log.connect(self.log.append)
        self.worker.signal_finalizado.connect(self.finalizar_generacion)
        self.worker.finished.connect(self._worker_finished)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    def finalizar_generacion(self, resultado):
        if resultado.get("ok"):
            self._mostrar_dialogo_exito(resultado["ruta_salida"])
        else:
            QMessageBox.critical(self, "Error",
                                 f"No se pudo generar la tarifa:\n\n{resultado.get('error')}")

    def _mostrar_dialogo_exito(self, ruta_excel):
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout

        dlg = QDialog(self)
        dlg.setWindowTitle("Tarifa generada")
        dlg.setMinimumWidth(400)
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel(
            f"<b>Tarifa generada correctamente.</b><br><br>"
            f"Archivo: {os.path.basename(ruta_excel)}"
        ))

        btns = QHBoxLayout()
        btn_excel  = QPushButton("Abrir Excel")
        btn_pdf    = QPushButton("Exportar a PDF")
        btn_cerrar = QPushButton("Cerrar")
        btns.addWidget(btn_excel)
        btns.addWidget(btn_pdf)
        btns.addWidget(btn_cerrar)
        lay.addLayout(btns)

        def abrir_excel():
            os.startfile(ruta_excel)

        def exportar_pdf():
            from scripts_PyQt6.utils.pdf_exporter import convertir_a_pdf
            btn_pdf.setEnabled(False)
            btn_pdf.setText("Convirtiendo...")
            dlg.repaint()
            try:
                ruta_pdf = convertir_a_pdf(ruta_excel)
                btn_pdf.setText("Exportar a PDF")
                btn_pdf.setEnabled(True)
                reply = QMessageBox.question(dlg, "PDF generado", "Abrir el PDF ahora?")
                if reply == QMessageBox.StandardButton.Yes:
                    os.startfile(ruta_pdf)
            except Exception as e:
                btn_pdf.setText("Exportar a PDF")
                btn_pdf.setEnabled(True)
                QMessageBox.critical(dlg, "Error", str(e))

        btn_excel.clicked.connect(abrir_excel)
        btn_pdf.clicked.connect(exportar_pdf)
        btn_cerrar.clicked.connect(dlg.accept)
        dlg.exec()

    def _worker_finished(self):
        self.progreso.setVisible(False)
        self.btn_generar.setEnabled(True)
        self.worker = None

    def _stop_worker(self):
        if self.worker and self.worker.isRunning():
            self.worker.requestInterruption()
            if not self.worker.wait(1000):
                self.worker.terminate()
                self.worker.wait()