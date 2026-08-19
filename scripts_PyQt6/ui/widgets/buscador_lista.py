"""
ui/widgets/buscador_lista.py
-----------------------------
Widget de búsqueda en tiempo real + seleccionar todos para QListWidget
con items chequeables.

Uso:
    self.buscador = BuscadorLista(self.lista_proveedores, placeholder="Buscar...")
    layout.addWidget(self.buscador)
    layout.addWidget(self.lista_proveedores)

Características:
  - Filtra items mientras escribes (solo oculta, no elimina)
  - Items marcados se conservan aunque estén ocultos por el filtro
  - Casilla "Seleccionar todos" marca/desmarca los items visibles
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QCheckBox, QLabel
from PyQt6.QtCore import Qt


class BuscadorLista(QWidget):
    """
    Barra de búsqueda + checkbox de selección total para QListWidget checkeable.
    """

    def __init__(self, lista_widget, placeholder: str = "Buscar...", parent=None):
        super().__init__(parent)
        self.lista = lista_widget

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 2)
        layout.setSpacing(2)

        # Fila buscador
        fila_busqueda = QHBoxLayout()
        lbl = QLabel("🔍")
        lbl.setFixedWidth(24)
        fila_busqueda.addWidget(lbl)

        self.input = QLineEdit()
        self.input.setPlaceholderText(placeholder)
        self.input.setClearButtonEnabled(True)
        self.input.textChanged.connect(self._filtrar)
        fila_busqueda.addWidget(self.input)
        layout.addLayout(fila_busqueda)

        # Fila seleccionar todos
        self.chk_todos = QCheckBox("Seleccionar todos")
        self.chk_todos.setTristate(False)
        self.chk_todos.stateChanged.connect(self._toggle_todos)
        layout.addWidget(self.chk_todos)

        # Actualizar estado del checkbox cuando cambia la lista
        self.lista.itemChanged.connect(self._actualizar_estado_todos)

    # ------------------------------------------------------------------
    # Filtrado
    # ------------------------------------------------------------------

    def _filtrar(self, texto: str):
        """Muestra solo los items que contienen el texto. Conserva el estado de check."""
        texto = texto.strip().lower()
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            coincide = not texto or texto in item.text().lower()
            item.setHidden(not coincide)

        self._actualizar_estado_todos()

    # ------------------------------------------------------------------
    # Seleccionar / deseleccionar todos
    # ------------------------------------------------------------------

    def _toggle_todos(self, state):
        """Marca o desmarca todos los items visibles."""
        # Desconectar temporalmente para evitar bucle de señales
        self.lista.itemChanged.disconnect(self._actualizar_estado_todos)
        self.chk_todos.stateChanged.disconnect(self._toggle_todos)

        nuevo_estado = Qt.CheckState.Checked if state == 2 else Qt.CheckState.Unchecked

        for i in range(self.lista.count()):
            item = self.lista.item(i)
            if not item.isHidden():
                item.setCheckState(nuevo_estado)

        # Reconectar señales
        self.lista.itemChanged.connect(self._actualizar_estado_todos)
        self.chk_todos.stateChanged.connect(self._toggle_todos)
        self._actualizar_estado_todos()

    def _actualizar_estado_todos(self):
        """Actualiza el texto del checkbox según los items visibles marcados."""
        # Desconectar para evitar bucle
        self.chk_todos.stateChanged.disconnect(self._toggle_todos)

        visibles       = [self.lista.item(i) for i in range(self.lista.count())
                         if not self.lista.item(i).isHidden()]
        marcados       = [i for i in visibles if i.checkState() == Qt.CheckState.Checked]
        total_visibles = len(visibles)
        total_marcados = len(marcados)

        if total_marcados == 0:
            self.chk_todos.setCheckState(Qt.CheckState.Unchecked)
            self.chk_todos.setText("Seleccionar todos")
        elif total_marcados == total_visibles:
            self.chk_todos.setCheckState(Qt.CheckState.Checked)
            self.chk_todos.setText(f"Todos seleccionados ({total_marcados})")
        else:
            self.chk_todos.setCheckState(Qt.CheckState.Unchecked)
            self.chk_todos.setText(f"Seleccionar todos ({total_marcados} marcados)")

        self.chk_todos.stateChanged.connect(self._toggle_todos)

    def limpiar(self):
        """Limpia el buscador y muestra todos los items."""
        self.input.clear()