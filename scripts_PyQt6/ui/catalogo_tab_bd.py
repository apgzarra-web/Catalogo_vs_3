"""
ui/catalogo_tab_bd.py
---------------------
Pestaña principal de generación del catálogo.

Cambios respecto a la versión anterior:
  - wait(50) en hilo principal eliminado (bloqueaba UI)
  - requestInterruption conectado correctamente via should_stop
  - Consultas BD separadas en _consultar_datos_bd()
  - Doble query a Proveedor eliminada (una sola query, dos dicts)
  - Preparación de productos separada en _preparar_productos()
  - Preparación de opciones separada en _preparar_opciones()
  - Importaciones muertas eliminadas (os, Base, ruta_excel, ruta_config)
  - abrir_dialogo limpio como orquestador
"""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QTextEdit, QProgressBar, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QCoreApplication

from scripts_PyQt6.ui.dialogo_catalogo_bd import DialogoCatalogo
from scripts_PyQt6.catalogo_controller import generar_catalogo
#from scripts_PyQt6.config_rutas_APG import ruta_imagenes
from scripts_PyQt6.config_rutas_ZARRA import ruta_imagenes
from scripts_PyQt6.models import Producto, Proveedor, Familia, Denominacion, Hoja

logger = logging.getLogger(__name__)


# ============================================================
#  HILO DE TRABAJO
# ============================================================

class CatalogoWorker(QThread):
    signal_log       = pyqtSignal(str)
    signal_progreso  = pyqtSignal(int)
    signal_finalizado = pyqtSignal(dict)

    def __init__(self, opciones):
        super().__init__()
        self.opciones = opciones

    def run(self):
        try:
            resultado = generar_catalogo(
                self.opciones,
                callback_log=self.signal_log.emit,
                callback_progreso=self.signal_progreso.emit,
                should_stop=self.isInterruptionRequested,
            )
        except Exception as e:
            import traceback
            resultado = {"ok": False, "error": str(e) + "\n" + traceback.format_exc()}

        self.signal_finalizado.emit(resultado)


# ============================================================
#  PESTAÑA PRINCIPAL
# ============================================================

class CatalogoTab(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.worker  = None

        layout = QVBoxLayout(self)

        self.btn_generar = QPushButton("Generar catálogo")
        self.btn_generar.setFixedHeight(40)
        self.btn_generar.clicked.connect(self.abrir_dialogo)
        layout.addWidget(self.btn_generar)

        self.progreso = QProgressBar()
        self.progreso.setValue(0)
        self.progreso.setVisible(False)
        layout.addWidget(self.progreso)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMinimumHeight(200)
        layout.addWidget(self.log)

        if QCoreApplication.instance():
            QCoreApplication.instance().aboutToQuit.connect(self._stop_worker)

    # ------------------------------------------------------------------
    # Consultas BD (hilo principal)
    # ------------------------------------------------------------------

    def _consultar_datos_bd(self) -> dict:
        """
        Una sola pasada por cada tabla.
        Construye todos los dicts necesarios para el diálogo y el worker.
        """
        proveedores_raw    = self.session.query(Proveedor).all()
        familias_raw       = self.session.query(Familia).all()
        denominaciones_raw = self.session.query(Denominacion).all()
        productos_raw      = self.session.query(Producto).all()
        hojas_ordenadas    = self.session.query(Hoja).order_by(Hoja.orden.asc()).all()

        # Dict {familia_id: orden} para ordenar en el generador
        familias_orden = {str(f.codigo): f.orden for f in familias_raw}

        return {
            "familias":      {str(f.codigo): {"nombre": f.nombre} for f in familias_raw},
            "proveedores":   {str(p.codigo): {"nombre": p.nombre} for p in proveedores_raw},
            "denominaciones":{str(d.codigo): {"nombre": d.nombre} for d in denominaciones_raw},
            "productos":     [
                {
                    "codigo":          str(p.codigo),
                    "descripcion":     p.nombre,
                    "proveedor_id":    str(p.proveedor_id),
                    "familia_id":      str(p.familia_id),
                    "denominacion_id": str(p.denominacion_id) if p.denominacion_id else "",
                    "precio":          p.precio,
                    "unidades":        p.unidades,
                    "filtros":         p.filtros or "",
                    "hoja":            p.hoja or "SIN ASIGNAR",
                    "promocion":       p.promocion,
                    "sin_cargo":       p.sin_cargo,
                    "metadata_url":    p.metadata_url or "",
                }
                for p in productos_raw
            ],
            "proveedores_worker": {
                str(p.codigo): {"nombre": p.nombre, "logo": p.logo or ""}
                for p in proveedores_raw
            },
            "familias_orden": familias_orden,
            "hojas_config":   hojas_ordenadas,
        }

    # ------------------------------------------------------------------
    # Preparación de productos para el worker
    # ------------------------------------------------------------------

    def _preparar_productos(self, productos_filtrados: list, familias_orden: dict) -> list:
        """Enriquece los productos filtrados con los campos que necesita el generador."""
        return [
            {
                "codigo":        str(p.get("codigo", "")),
                "descripcion":   p.get("descripcion", ""),
                "precio":        p.get("precio", 0.0),
                "unidades":      p.get("unidades"),
                "proveedor_id":  str(p.get("proveedor_id", "")),
                "promocion":     p.get("promocion"),
                "sin_cargo":     p.get("sin_cargo"),
                "filtros":       p.get("filtros", ""),
                "metadata":      {"web": p.get("metadata_url", "")},
                "hoja":          p.get("hoja", "SIN ASIGNAR"),
                # orden de la familia para jerarquizar en el generador
                "familia_orden": familias_orden.get(str(p.get("familia_id", "")), 999),
            }
            for p in productos_filtrados
        ]

    def _preparar_opciones(self, opciones_usuario: dict, datos_bd: dict) -> dict:
        """Añade a las opciones del usuario los datos de BD que necesita el worker."""
        opciones_usuario["hojas_config"]      = datos_bd["hojas_config"]
        opciones_usuario["ruta_imagenes"]     = ruta_imagenes
        opciones_usuario["datos_proveedores"] = datos_bd["proveedores_worker"]
        opciones_usuario["familias_orden"]    = datos_bd["familias_orden"]
        return opciones_usuario

    # ------------------------------------------------------------------
    # Abrir diálogo
    # ------------------------------------------------------------------

    def abrir_dialogo(self):
        datos_bd = self._consultar_datos_bd()

        dlg = DialogoCatalogo(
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
            QMessageBox.warning(self, "Ruta no válida", "Debes seleccionar un archivo de salida.")
            return

        opciones["productos_filtrados"] = self._preparar_productos(
            opciones["productos_filtrados"],
            datos_bd["familias_orden"]
        )
        opciones = self._preparar_opciones(opciones, datos_bd)

        self.iniciar_generacion(opciones)

    # ------------------------------------------------------------------
    # Generación en hilo
    # ------------------------------------------------------------------

    def iniciar_generacion(self, opciones):
        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "En curso", "Ya hay un catálogo generándose.")
            return

        self.log.clear()
        self.progreso.setValue(0)
        self.progreso.setVisible(True)
        self.btn_generar.setEnabled(False)

        self.worker = CatalogoWorker(opciones)
        self.worker.signal_log.connect(self.agregar_log)
        self.worker.signal_progreso.connect(self.actualizar_progreso)
        self.worker.signal_finalizado.connect(self.finalizar_generacion)
        self.worker.finished.connect(self._worker_finished)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    # ------------------------------------------------------------------
    # Callbacks
    # ------------------------------------------------------------------

    def agregar_log(self, texto):
        self.log.append(texto)

    def actualizar_progreso(self, valor):
        self.progreso.setValue(valor)

    def finalizar_generacion(self, resultado):
        if resultado.get("ok"):
            self._mostrar_dialogo_exito(resultado)
        else:
            QMessageBox.critical(
                self, "Error",
                f"No se pudo generar el catálogo:\n\n{resultado.get('error')}"
            )

    def _mostrar_dialogo_exito(self, resultado):
        """
        Muestra el diálogo de éxito con tres opciones:
          - Abrir PPTX
          - Exportar a PDF
          - Cerrar
        """
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QHBoxLayout
        import os
        import subprocess

        ruta_pptx = resultado["ruta_salida"]

        dlg = QDialog(self)
        dlg.setWindowTitle("Catálogo generado")
        dlg.setMinimumWidth(400)

        layout = QVBoxLayout(dlg)

        lbl = QLabel(
            f"<b>Catálogo creado correctamente.</b><br><br>"
            f"Archivo: {os.path.basename(ruta_pptx)}<br>"
            f"Slides generadas: {resultado['slides_generadas']}<br>"
            f"Productos incluidos: {resultado['productos_totales']}"
        )
        lbl.setWordWrap(True)
        layout.addWidget(lbl)
        layout.addSpacing(12)

        botones = QHBoxLayout()

        btn_pptx = QPushButton("📊 Abrir PPTX")
        btn_pdf  = QPushButton("📄 Exportar a PDF")
        btn_cerrar = QPushButton("Cerrar")

        botones.addWidget(btn_pptx)
        botones.addWidget(btn_pdf)
        botones.addWidget(btn_cerrar)
        layout.addLayout(botones)

        def abrir_pptx():
            try:
                os.startfile(ruta_pptx)
            except Exception as e:
                QMessageBox.warning(dlg, "Error", f"No se pudo abrir el archivo:\n{e}")

        def exportar_pdf():
            from scripts_PyQt6.utils.pdf_exporter import convertir_a_pdf
            btn_pdf.setEnabled(False)
            btn_pdf.setText("⏳ Convirtiendo...")
            dlg.repaint()
            try:
                ruta_pdf = convertir_a_pdf(ruta_pptx)
                btn_pdf.setText("📄 Exportar a PDF")
                btn_pdf.setEnabled(True)
                reply = QMessageBox.question(
                    dlg, "PDF generado",
                    f"PDF creado correctamente.\n\n¿Quieres abrirlo ahora?",
                )
                if reply == QMessageBox.StandardButton.Yes:
                    os.startfile(ruta_pdf)
            except Exception as e:
                btn_pdf.setText("📄 Exportar a PDF")
                btn_pdf.setEnabled(True)
                QMessageBox.critical(dlg, "Error al exportar", str(e))

        btn_pptx.clicked.connect(abrir_pptx)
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