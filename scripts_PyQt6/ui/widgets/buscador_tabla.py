"""
ui/widgets/buscador_tabla.py
-----------------------------
Widget de búsqueda en tiempo real para QTableWidget.

Uso:
    self.buscador = BuscadorTabla(self.tabla)
    layout.addWidget(self.buscador)

Al escribir en el campo de texto, filtra las filas de la tabla
ocultando las que no contienen el texto buscado en ninguna columna.
"""

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLineEdit, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon


class BuscadorTabla(QWidget):
    """
    Barra de búsqueda que filtra en tiempo real las filas de un QTableWidget.
    Se conecta a la tabla en el constructor — no requiere configuración adicional.
    """

    def __init__(self, tabla, placeholder: str = "Buscar...", parent=None):
        super().__init__(parent)
        self.tabla = tabla

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 4)

        lbl = QLabel("🔍")
        lbl.setFixedWidth(24)
        layout.addWidget(lbl)

        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        self.input.setClearButtonEnabled(True)  # botón X para limpiar
        self.input.textChanged.connect(self._filtrar)
        layout.addWidget(self.input)

    def _filtrar(self, texto: str):
        """Muestra solo las filas que contienen el texto en alguna columna."""
        texto = texto.strip().lower()

        for fila in range(self.tabla.rowCount()):
            mostrar = False

            if not texto:
                mostrar = True
            else:
                for col in range(self.tabla.columnCount()):
                    item = self.tabla.item(fila, col)
                    if item and texto in item.text().lower():
                        mostrar = True
                        break

            self.tabla.setRowHidden(fila, not mostrar)

    def limpiar(self):
        """Limpia el buscador y muestra todas las filas."""
        self.input.clear()
