from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QFrame, QDialog, QFormLayout, QLineEdit,
                             QComboBox, QTextEdit, QDialogButtonBox,
                             QMessageBox, QHeaderView)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from modules.styles import (MAIN_STYLE, AQUA, WHITE, GREEN, ORANGE, RED, GRAY,
                             NAVY2, DARK)
from modules import database as db


CATS  = ["kayak", "gaivota", "sup"]
CAT_ICONS = {"kayak": "🚣", "gaivota": "🛶", "sup": "🏄"}
STATUSES = ["disponivel", "alugado", "manutencao", "indisponivel"]
STATUS_COLORS = {
    "disponivel":    GREEN,
    "alugado":       ORANGE,
    "manutencao":    "#9B59B6",
    "indisponivel":  RED,
}
STATUS_LABELS = {
    "disponivel": "Disponível",
    "alugado": "Alugado",
    "manutencao": "Manutenção",
    "indisponivel": "Indisponível",
}


class ItemDialog(QDialog):
    def __init__(self, item=None, parent=None):
        super().__init__(parent)
        self.item = item
        self.setWindowTitle("Editar Item" if item else "Novo Item de Inventário")
        self.setMinimumWidth(400)
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        if item:
            self._populate(item)

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("✏️  " + ("Editar Item" if self.item else "Adicionar Item"))
        title.setStyleSheet(f"font-size:18px; font-weight:700; color:{WHITE};")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color:{AQUA}; font-weight:600; font-size:11px; letter-spacing:1px;")
            return l

        self.cat_combo = QComboBox()
        self.cat_combo.addItems(CATS)
        form.addRow(lbl("CATEGORIA"), self.cat_combo)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("ex: Kayak Simples 3")
        form.addRow(lbl("NOME"), self.name_edit)

        self.id_edit = QLineEdit()
        self.id_edit.setPlaceholderText("ex: KS-003")
        form.addRow(lbl("IDENTIFICADOR"), self.id_edit)

        self.status_combo = QComboBox()
        self.status_combo.addItems(STATUSES)
        form.addRow(lbl("ESTADO"), self.status_combo)

        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("Notas...")
        self.notes_edit.setMaximumHeight(70)
        form.addRow(lbl("NOTAS"), self.notes_edit)

        layout.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓  Guardar")
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _populate(self, item):
        self.cat_combo.setCurrentText(item['category'])
        self.name_edit.setText(item['name'])
        self.id_edit.setText(item['identifier'])
        self.status_combo.setCurrentText(item['status'])
        self.notes_edit.setPlainText(item.get('notes') or "")

    def _validate(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Erro", "O nome é obrigatório.")
            return
        if not self.id_edit.text().strip():
            QMessageBox.warning(self, "Erro", "O identificador é obrigatório.")
            return
        self.accept()

    def get_data(self):
        return {
            "category":   self.cat_combo.currentText(),
            "name":       self.name_edit.text().strip(),
            "identifier": self.id_edit.text().strip(),
            "status":     self.status_combo.currentText(),
            "notes":      self.notes_edit.toPlainText().strip(),
        }


class InventoryWidget(QWidget):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.is_staff = user['role'] == 'staff'
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        self._refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("📦  Inventário")
        title.setObjectName("title_label")
        hdr.addWidget(title)
        hdr.addStretch()

        # Filter
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Todos"] + CATS)
        self.filter_combo.setFixedWidth(140)
        self.filter_combo.currentTextChanged.connect(self._refresh)
        hdr.addWidget(QLabel("Filtrar:"))
        hdr.addWidget(self.filter_combo)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["Todos"] + STATUSES)
        self.status_filter.setFixedWidth(140)
        self.status_filter.currentTextChanged.connect(self._refresh)
        hdr.addWidget(QLabel("Estado:"))
        hdr.addWidget(self.status_filter)

        if self.is_staff:
            add_btn = QPushButton("＋  Adicionar Item")
            add_btn.setObjectName("btn_success")
            add_btn.clicked.connect(self._add_item)
            hdr.addWidget(add_btn)

        layout.addLayout(hdr)

        # Summary chips
        self.chips_row = QHBoxLayout()
        self.chips_row.setSpacing(8)
        layout.addLayout(self.chips_row)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["CATEGORIA", "NOME", "ID", "ESTADO", "NOTAS", "AÇÕES"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def _refresh(self):
        cat = self.filter_combo.currentText()
        cat = None if cat == "Todos" else cat
        st  = self.status_filter.currentText()
        st  = None if st == "Todos" else st
        items = db.get_inventory(category=cat, status=st)

        # Clear chips
        while self.chips_row.count():
            item = self.chips_row.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        # Compute chips
        for c in CATS:
            all_c = db.get_inventory(category=c)
            avail = [x for x in all_c if x['status']=='disponivel']
            chip = QFrame()
            chip.setStyleSheet(f"background:{NAVY2}; border-radius:20px; padding:4px 12px;")
            ch = QHBoxLayout(chip)
            ch.setContentsMargins(10, 4, 10, 4)
            ch.setSpacing(6)
            icon = QLabel(CAT_ICONS[c])
            icon.setStyleSheet("font-size:14px;")
            ch.addWidget(icon)
            txt = QLabel(f"{c.capitalize()}  {len(avail)}/{len(all_c)}")
            txt.setStyleSheet(f"color:{WHITE}; font-size:12px; font-weight:600;")
            ch.addWidget(txt)
            self.chips_row.addWidget(chip)
        self.chips_row.addStretch()

        # Table
        self.table.setRowCount(len(items))
        for row, it in enumerate(items):
            cat_lbl = f"{CAT_ICONS.get(it['category'],'')} {it['category']}"
            self.table.setItem(row, 0, QTableWidgetItem(cat_lbl))
            self.table.setItem(row, 1, QTableWidgetItem(it['name']))
            self.table.setItem(row, 2, QTableWidgetItem(it['identifier']))

            status_item = QTableWidgetItem(STATUS_LABELS.get(it['status'], it['status']))
            color = STATUS_COLORS.get(it['status'], WHITE)
            status_item.setForeground(QColor(color))
            self.table.setItem(row, 3, status_item)

            self.table.setItem(row, 4, QTableWidgetItem(it.get('notes') or "—"))

            # Action buttons
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(4)

            if self.is_staff:
                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 28)
                edit_btn.setStyleSheet(f"background:rgba(0,180,216,0.2); border-radius:4px; font-size:13px;")
                edit_btn.setToolTip("Editar")
                edit_btn.clicked.connect(lambda _, i=it: self._edit_item(i))
                action_layout.addWidget(edit_btn)

                del_btn = QPushButton("🗑️")
                del_btn.setFixedSize(30, 28)
                del_btn.setStyleSheet(f"background:rgba(231,76,60,0.2); border-radius:4px; font-size:13px;")
                del_btn.setToolTip("Remover")
                del_btn.clicked.connect(lambda _, i=it: self._delete_item(i))
                action_layout.addWidget(del_btn)

            action_layout.addStretch()
            self.table.setCellWidget(row, 5, action_widget)
            self.table.setRowHeight(row, 42)

    def _add_item(self):
        dlg = ItemDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            ok, msg = db.add_inventory_item(d['category'], d['name'], d['identifier'], d['notes'])
            if ok:
                self._refresh()
            else:
                QMessageBox.warning(self, "Erro", msg)

    def _edit_item(self, item):
        dlg = ItemDialog(item=item, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            ok, msg = db.update_inventory_item(item['id'], d['category'], d['name'],
                                                d['identifier'], d['status'], d['notes'])
            if ok:
                self._refresh()
            else:
                QMessageBox.warning(self, "Erro", msg)

    def _delete_item(self, item):
        reply = QMessageBox.question(self, "Confirmar Remoção",
            f"Remover '{item['name']}' do inventário?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            db.delete_inventory_item(item['id'])
            self._refresh()
