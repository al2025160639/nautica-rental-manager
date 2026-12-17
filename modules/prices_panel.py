from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QDialog, QFormLayout, QLineEdit, QComboBox,
                             QDoubleSpinBox, QSpinBox, QDialogButtonBox,
                             QMessageBox, QHeaderView, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from modules.styles import MAIN_STYLE, AQUA, WHITE, GREEN, GRAY, NAVY2, ORANGE
from modules import database as db


CATS = ["kayak", "gaivota", "sup"]
CAT_ICONS = {"kayak": "🚣", "gaivota": "🛶", "sup": "🏄"}


class PriceDialog(QDialog):
    def __init__(self, price=None, parent=None):
        super().__init__(parent)
        self.price = price
        self.setWindowTitle("Editar Preço" if price else "Novo Preço")
        self.setMinimumWidth(380)
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        if price:
            self._populate(price)

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("💶  " + ("Editar Preço" if self.price else "Novo Preço"))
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

        self.label_edit = QLineEdit()
        self.label_edit.setPlaceholderText("ex: 1 hora, 30 min, Meio dia…")
        form.addRow(lbl("ETIQUETA"), self.label_edit)

        self.mins_spin = QSpinBox()
        self.mins_spin.setMinimum(5)
        self.mins_spin.setMaximum(1440)
        self.mins_spin.setSuffix("  min")
        form.addRow(lbl("DURAÇÃO (MINUTOS)"), self.mins_spin)

        self.price_spin = QDoubleSpinBox()
        self.price_spin.setMinimum(0)
        self.price_spin.setMaximum(9999)
        self.price_spin.setDecimals(2)
        self.price_spin.setSuffix("  €")
        form.addRow(lbl("PREÇO"), self.price_spin)

        layout.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓  Guardar")
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _populate(self, p):
        self.cat_combo.setCurrentText(p['category'])
        self.label_edit.setText(p['duration_label'])
        self.mins_spin.setValue(p['duration_minutes'])
        self.price_spin.setValue(p['price'])

    def _validate(self):
        if not self.label_edit.text().strip():
            QMessageBox.warning(self, "Erro", "A etiqueta é obrigatória.")
            return
        self.accept()

    def get_data(self):
        return {
            "category":         self.cat_combo.currentText(),
            "duration_label":   self.label_edit.text().strip(),
            "duration_minutes": self.mins_spin.value(),
            "price":            self.price_spin.value(),
        }


class PricesWidget(QWidget):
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

        hdr = QHBoxLayout()
        title = QLabel("💶  Tabela de Preços")
        title.setObjectName("title_label")
        hdr.addWidget(title)
        hdr.addStretch()

        if self.is_staff:
            add_btn = QPushButton("＋  Novo Preço")
            add_btn.setObjectName("btn_success")
            add_btn.clicked.connect(self._add_price)
            hdr.addWidget(add_btn)
        else:
            note = QLabel("🔒  Apenas staff pode editar preços")
            note.setStyleSheet(f"color:{GRAY}; font-size:11px;")
            hdr.addWidget(note)

        layout.addLayout(hdr)

        # Price cards per category
        self.cards_layout = QHBoxLayout()
        self.cards_layout.setSpacing(14)
        layout.addLayout(self.cards_layout)

        # Full table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["CATEGORIA", "ETIQUETA", "DURAÇÃO", "PREÇO", "AÇÕES"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

    def _refresh(self):
        prices = db.get_prices()

        # Rebuild category cards
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for cat in CATS:
            cat_prices = [p for p in prices if p['category'] == cat]
            card = QFrame()
            card.setObjectName("stat_card")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(14, 12, 14, 12)
            card_layout.setSpacing(6)

            hdr_lbl = QLabel(f"{CAT_ICONS[cat]} {cat.capitalize()}")
            hdr_lbl.setStyleSheet(f"color:{WHITE}; font-weight:700; font-size:14px;")
            card_layout.addWidget(hdr_lbl)

            for p in cat_prices:
                row = QHBoxLayout()
                dur_lbl = QLabel(p['duration_label'])
                dur_lbl.setStyleSheet(f"color:{GRAY}; font-size:12px;")
                row.addWidget(dur_lbl)
                row.addStretch()
                val_lbl = QLabel(f"{p['price']:.2f} €")
                val_lbl.setStyleSheet(f"color:{AQUA}; font-size:13px; font-weight:700;")
                row.addWidget(val_lbl)
                card_layout.addLayout(row)

            if not cat_prices:
                card_layout.addWidget(QLabel("Sem preços definidos"))

            self.cards_layout.addWidget(card)

        # Table
        self.table.setRowCount(len(prices))
        for row, p in enumerate(prices):
            cat_lbl = f"{CAT_ICONS.get(p['category'],'')} {p['category']}"
            self.table.setItem(row, 0, QTableWidgetItem(cat_lbl))
            self.table.setItem(row, 1, QTableWidgetItem(p['duration_label']))
            self.table.setItem(row, 2, QTableWidgetItem(f"{p['duration_minutes']} min"))

            price_item = QTableWidgetItem(f"{p['price']:.2f} €")
            price_item.setForeground(QColor(AQUA))
            self.table.setItem(row, 3, price_item)

            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(4)

            if self.is_staff:
                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 28)
                edit_btn.setStyleSheet(f"background:rgba(0,180,216,0.2); border-radius:4px; font-size:13px;")
                edit_btn.clicked.connect(lambda _, pr=p: self._edit_price(pr))
                action_layout.addWidget(edit_btn)

                del_btn = QPushButton("🗑️")
                del_btn.setFixedSize(30, 28)
                del_btn.setStyleSheet(f"background:rgba(231,76,60,0.2); border-radius:4px; font-size:13px;")
                del_btn.clicked.connect(lambda _, pr=p: self._delete_price(pr))
                action_layout.addWidget(del_btn)

            action_layout.addStretch()
            self.table.setCellWidget(row, 4, action_widget)
            self.table.setRowHeight(row, 42)

    def _add_price(self):
        dlg = PriceDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            db.add_price(d['category'], d['duration_label'], d['duration_minutes'], d['price'])
            self._refresh()

    def _edit_price(self, price):
        dlg = PriceDialog(price=price, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            db.update_price(price['id'], d['category'], d['duration_label'],
                            d['duration_minutes'], d['price'])
            self._refresh()

    def _delete_price(self, price):
        reply = QMessageBox.question(self, "Remover Preço",
            f"Remover preço '{price['duration_label']}' para {price['category']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            db.delete_price(price['id'])
            self._refresh()
