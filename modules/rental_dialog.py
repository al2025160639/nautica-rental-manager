from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLabel, QLineEdit, QComboBox, QSpinBox, QPushButton,
                             QFrame, QTextEdit, QMessageBox, QDateTimeEdit)
from PyQt6.QtCore import Qt, QDateTime, QTime
from PyQt6.QtGui import QFont
from modules.styles import MAIN_STYLE, AQUA, NAVY2, WHITE, GREEN, GRAY, SAND
from modules import database as db
from datetime import datetime, timedelta


class RentalDialog(QDialog):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("Novo Aluguer")
        self.setMinimumWidth(520)
        self.setStyleSheet(MAIN_STYLE)
        self.rental_id = None
        self.total_value = 0.0
        self._build_ui()
        self._refresh_items()
        self._refresh_prices()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Title
        title = QLabel("⛵  Novo Aluguer")
        title.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {WHITE};")
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: rgba(0,180,216,0.3);")
        layout.addWidget(sep)

        form = QFormLayout()
        form.setSpacing(10)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        def lbl(txt):
            l = QLabel(txt)
            l.setStyleSheet(f"color: {AQUA}; font-weight: 600; font-size: 11px; "
                            f"letter-spacing: 1px;")
            return l

        # Client name
        self.client_name = QLineEdit()
        self.client_name.setPlaceholderText("Nome do cliente (opcional)")
        form.addRow(lbl("CLIENTE"), self.client_name)

        # Category filter
        self.cat_combo = QComboBox()
        self.cat_combo.addItems(["Todos", "kayak", "gaivota", "sup"])
        self.cat_combo.currentTextChanged.connect(self._refresh_items)
        form.addRow(lbl("CATEGORIA"), self.cat_combo)

        # Item selection
        self.item_combo = QComboBox()
        form.addRow(lbl("EMBARCAÇÃO"), self.item_combo)

        # Quantity
        self.qty_spin = QSpinBox()
        self.qty_spin.setMinimum(1)
        self.qty_spin.setMaximum(20)
        form.addRow(lbl("QUANTIDADE"), self.qty_spin)

        # Price/duration
        self.price_combo = QComboBox()
        self.price_combo.currentIndexChanged.connect(self._update_total)
        form.addRow(lbl("DURAÇÃO / PREÇO"), self.price_combo)

        # Start time
        self.start_dt = QDateTimeEdit(QDateTime.currentDateTime())
        self.start_dt.setDisplayFormat("dd/MM/yyyy  HH:mm")
        self.start_dt.setCalendarPopup(True)
        self.start_dt.dateTimeChanged.connect(self._update_return_time)
        form.addRow(lbl("INÍCIO"), self.start_dt)

        # Expected return (auto-computed, but editable)
        self.return_dt = QDateTimeEdit(QDateTime.currentDateTime().addSecs(3600))
        self.return_dt.setDisplayFormat("dd/MM/yyyy  HH:mm")
        self.return_dt.setCalendarPopup(True)
        form.addRow(lbl("RETORNO PREVISTO"), self.return_dt)

        # Notes
        self.notes = QTextEdit()
        self.notes.setPlaceholderText("Observações...")
        self.notes.setMaximumHeight(70)
        form.addRow(lbl("NOTAS"), self.notes)

        layout.addLayout(form)

        # ── Total display ──
        total_frame = QFrame()
        total_frame.setObjectName("stat_card")
        total_layout = QHBoxLayout(total_frame)
        total_layout.setContentsMargins(16, 12, 16, 12)

        total_lbl = QLabel("TOTAL DO ALUGUER")
        total_lbl.setStyleSheet(f"font-size: 11px; color: {AQUA}; font-weight: 700; "
                                f"letter-spacing: 1px;")
        total_layout.addWidget(total_lbl)
        total_layout.addStretch()

        self.total_display = QLabel("0,00 €")
        self.total_display.setStyleSheet(f"font-size: 24px; font-weight: 800; color: {WHITE};")
        total_layout.addWidget(self.total_display)
        layout.addWidget(total_frame)

        # ── Buttons ──
        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.setObjectName("btn_ghost")
        cancel_btn.clicked.connect(self.reject)

        self.confirm_btn = QPushButton("✓  Confirmar Aluguer")
        self.confirm_btn.setObjectName("btn_success")
        self.confirm_btn.clicked.connect(self._confirm)

        btn_row.addWidget(cancel_btn)
        btn_row.addStretch()
        btn_row.addWidget(self.confirm_btn)
        layout.addLayout(btn_row)

    def _refresh_items(self):
        self.item_combo.clear()
        cat = self.cat_combo.currentText()
        cat = None if cat == "Todos" else cat
        items = db.get_inventory(category=cat, status="disponivel")
        for it in items:
            label = f"{it['name']}  [{it['identifier']}]"
            self.item_combo.addItem(label, userData=it['id'])
        if not items:
            self.item_combo.addItem("— Sem embarcações disponíveis —", userData=None)
            self.confirm_btn.setEnabled(False)
        else:
            self.confirm_btn.setEnabled(True)
        self._refresh_prices()

    def _refresh_prices(self):
        self.price_combo.clear()
        cat = self.cat_combo.currentText()
        cat = None if cat == "Todos" else cat
        prices = db.get_prices(category=cat)
        for p in prices:
            label = f"{p['duration_label']}  —  {p['price']:.2f} €"
            self.price_combo.addItem(label, userData=p)
        self._update_total()

    def _update_total(self):
        p_data = self.price_combo.currentData()
        if p_data:
            self.total_value = p_data['price'] * self.qty_spin.value()
            self.total_display.setText(f"{self.total_value:.2f} €")
            # Update return time
            mins = p_data['duration_minutes']
            dt = self.start_dt.dateTime().addSecs(mins * 60)
            self.return_dt.setDateTime(dt)
        else:
            self.total_display.setText("0,00 €")

    def _update_return_time(self):
        p_data = self.price_combo.currentData()
        if p_data:
            mins = p_data['duration_minutes']
            dt = self.start_dt.dateTime().addSecs(mins * 60)
            self.return_dt.setDateTime(dt)

    def _confirm(self):
        item_id = self.item_combo.currentData()
        p_data = self.price_combo.currentData()

        if item_id is None:
            QMessageBox.warning(self, "Erro", "Seleciona uma embarcação disponível.")
            return
        if p_data is None:
            QMessageBox.warning(self, "Erro", "Seleciona uma duração/preço.")
            return

        start = self.start_dt.dateTime().toString("yyyy-MM-dd HH:mm:00")
        ret   = self.return_dt.dateTime().toString("yyyy-MM-dd HH:mm:00")
        total = p_data['price'] * self.qty_spin.value()

        self.rental_id = db.create_rental(
            user_id      = self.user['id'],
            item_id      = item_id,
            client_name  = self.client_name.text().strip() or "—",
            start_time   = start,
            expected_return = ret,
            price_id     = p_data['id'],
            total_value  = total,
            quantity     = self.qty_spin.value(),
            notes        = self.notes.toPlainText().strip()
        )
        self.total_value = total
        self.accept()
