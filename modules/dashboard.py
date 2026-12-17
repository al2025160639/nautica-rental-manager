from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QFrame, QScrollArea, QGridLayout,
                             QMessageBox, QDialog, QDialogButtonBox, QSpinBox,
                             QDoubleSpinBox, QFormLayout, QCheckBox)
from PyQt6.QtCore import Qt, QTimer, QDateTime, pyqtSignal
from PyQt6.QtGui import QFont
from modules.styles import (MAIN_STYLE, AQUA, NAVY, NAVY2, WHITE, GREEN,
                             ORANGE, RED, GRAY, DARK)
from modules import database as db
from modules.rental_dialog import RentalDialog
from datetime import datetime


CATEGORY_ICONS = {"kayak": "🚣", "gaivota": "🛶", "sup": "🏄"}
CATEGORY_LABELS = {"kayak": "Kayak", "gaivota": "Gaivota", "sup": "SUP"}


class RentalCard(QFrame):
    return_requested = pyqtSignal(dict)

    def __init__(self, rental, parent=None):
        super().__init__(parent)
        self.rental = rental
        self.setObjectName("card")
        self.setFixedHeight(135)
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(12)

        cat = self.rental.get('category', 'kayak')
        icon = CATEGORY_ICONS.get(cat, "⛵")

        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet(f"font-size: 28px;")
        icon_lbl.setFixedWidth(42)
        layout.addWidget(icon_lbl)

        info = QVBoxLayout()
        info.setSpacing(3)

        top_row = QHBoxLayout()
        name_lbl = QLabel(f"<b>{self.rental['item_name']}</b>  "
                          f"<span style='color:{GRAY};font-size:11px'>[{self.rental['identifier']}]</span>")
        name_lbl.setStyleSheet(f"color:{WHITE}; font-size:13px;")
        top_row.addWidget(name_lbl)
        top_row.addStretch()

        client_lbl = QLabel(f"👤 {self.rental['client_name']}")
        client_lbl.setStyleSheet(f"color:{GRAY}; font-size:11px;")
        top_row.addWidget(client_lbl)
        info.addLayout(top_row)

        # Times
        start = self.rental['start_time'][:16].replace('-','/')
        ret   = self.rental['expected_return'][:16].replace('-','/')
        time_lbl = QLabel(f"🕐 {start}  →  ⚑ {ret}")
        time_lbl.setStyleSheet(f"color:{AQUA}; font-size:11px;")
        info.addWidget(time_lbl)

        # Duration / staff
        dur_lbl = QLabel(f"📋 {self.rental.get('duration_label','—')}   "
                         f"👷 {self.rental['user_name']}")
        dur_lbl.setStyleSheet(f"color:{GRAY}; font-size:11px;")
        info.addWidget(dur_lbl)

        # Value
        val = self.rental.get('total_value') or 0
        val_lbl = QLabel(f"💶 {val:.2f} €")
        val_lbl.setStyleSheet(f"color:{GREEN}; font-size:12px; font-weight:700;")
        info.addWidget(val_lbl)

        layout.addLayout(info)
        layout.addStretch()

        # Countdown & return button
        right = QVBoxLayout()
        right.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.countdown_lbl = QLabel("…")
        self.countdown_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.countdown_lbl.setStyleSheet(f"color:{ORANGE}; font-size:13px; font-weight:700;")
        self.countdown_lbl.setFixedWidth(90)
        right.addWidget(self.countdown_lbl)

        return_btn = QPushButton("↩ Devolver")
        return_btn.setFixedWidth(90)
        return_btn.setObjectName("btn_warning")
        return_btn.clicked.connect(lambda: self.return_requested.emit(self.rental))
        right.addWidget(return_btn)
        layout.addLayout(right)

        self._update_countdown()

    def _update_countdown(self):
        try:
            expected = datetime.strptime(self.rental['expected_return'], "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = (expected - now).total_seconds()
            if diff < 0:
                mins_over = int(-diff // 60)
                self.countdown_lbl.setText(f"+{mins_over} min")
                self.countdown_lbl.setStyleSheet(f"color:{RED}; font-size:13px; font-weight:700;")
            else:
                h = int(diff // 3600)
                m = int((diff % 3600) // 60)
                if h > 0:
                    self.countdown_lbl.setText(f"{h}h {m:02d}m")
                else:
                    self.countdown_lbl.setText(f"{m} min")
                color = RED if diff < 600 else (ORANGE if diff < 900 else AQUA)
                self.countdown_lbl.setStyleSheet(f"color:{color}; font-size:13px; font-weight:700;")
        except Exception:
            self.countdown_lbl.setText("—")


class AvailabilityPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("card")
        self.setFixedWidth(210)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        title = QLabel("DISPONIBILIDADE")
        title.setStyleSheet(f"color:{AQUA}; font-size:10px; font-weight:700; letter-spacing:2px;")
        layout.addWidget(title)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: rgba(0,180,216,0.2);")
        layout.addWidget(sep)

        self.sections = {}
        for cat in ["kayak", "gaivota", "sup"]:
            icon = CATEGORY_ICONS[cat]
            lbl_title = QLabel(f"{icon} {CATEGORY_LABELS[cat]}")
            lbl_title.setStyleSheet(f"color:{WHITE}; font-weight:600; font-size:12px;")
            layout.addWidget(lbl_title)

            avail = QLabel("… disponíveis")
            avail.setStyleSheet(f"color:{GREEN}; font-size:11px;")
            layout.addWidget(avail)

            rented = QLabel("… alugados")
            rented.setStyleSheet(f"color:{ORANGE}; font-size:11px;")
            layout.addWidget(rented)

            self.sections[cat] = (avail, rented)

            if cat != "sup":
                sep2 = QFrame()
                sep2.setFrameShape(QFrame.Shape.HLine)
                sep2.setStyleSheet("color: rgba(255,255,255,0.06);")
                layout.addWidget(sep2)

        layout.addStretch()

    def refresh(self):
        for cat in ["kayak", "gaivota", "sup"]:
            av_items = db.get_inventory(category=cat, status="disponivel")
            rn_items = db.get_inventory(category=cat, status="alugado")
            avail_lbl, rented_lbl = self.sections[cat]
            avail_lbl.setText(f"✅ {len(av_items)} disponíve{'l' if len(av_items)==1 else 'is'}")
            rented_lbl.setText(f"🔄 {len(rn_items)} alugado{'s' if len(rn_items)!=1 else ''}")


class ReturnDialog(QDialog):
    def __init__(self, rental, parent=None):
        super().__init__(parent)
        self.rental = rental
        self.setWindowTitle("Devolver Embarcação")
        self.setMinimumWidth(420)
        self.setStyleSheet(MAIN_STYLE)
        self.fine_applied = False
        self.fine_amount = 0.0
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel(f"↩  Devolver:  {self.rental['item_name']}")
        title.setStyleSheet(f"font-size:17px; font-weight:700; color:{WHITE};")
        layout.addWidget(title)

        # Check if overdue
        try:
            expected = datetime.strptime(self.rental['expected_return'], "%Y-%m-%d %H:%M:%S")
            now = datetime.now()
            diff = (now - expected).total_seconds()
            self.is_overdue = diff > 0
            self.overdue_minutes = int(diff // 60) if diff > 0 else 0
        except:
            self.is_overdue = False
            self.overdue_minutes = 0

        if self.is_overdue:
            warn = QFrame()
            warn.setStyleSheet(f"background:rgba(231,76,60,0.15); border:1px solid {RED}; border-radius:8px;")
            warn_layout = QHBoxLayout(warn)
            warn_lbl = QLabel(f"⚠️  Atraso de <b>{self.overdue_minutes} min</b> em relação ao previsto!")
            warn_lbl.setStyleSheet(f"color:{RED}; font-size:13px;")
            warn_layout.addWidget(warn_lbl)
            layout.addWidget(warn)

            fine_frame = QFrame()
            fine_frame.setObjectName("card")
            fine_layout = QFormLayout(fine_frame)

            self.apply_fine_cb = QCheckBox("Aplicar multa por atraso")
            self.apply_fine_cb.setChecked(False)
            self.apply_fine_cb.toggled.connect(self._toggle_fine)
            fine_layout.addRow(self.apply_fine_cb)

            self.fine_spin = QDoubleSpinBox()
            self.fine_spin.setMinimum(0)
            self.fine_spin.setMaximum(500)
            self.fine_spin.setSuffix("  €")
            self.fine_spin.setDecimals(2)
            self.fine_spin.setValue(self.overdue_minutes * 0.5)
            self.fine_spin.setEnabled(False)
            fine_layout.addRow("Valor da multa:", self.fine_spin)
            self.apply_fine_cb.toggled.connect(self.fine_spin.setEnabled)

            layout.addWidget(fine_frame)

        # Summary
        val = self.rental.get('total_value') or 0
        sum_frame = QFrame()
        sum_frame.setObjectName("stat_card")
        sum_layout = QHBoxLayout(sum_frame)
        lbl2 = QLabel("TOTAL ALUGUER")
        lbl2.setStyleSheet(f"color:{AQUA}; font-size:11px; font-weight:700; letter-spacing:1px;")
        sum_layout.addWidget(lbl2)
        sum_layout.addStretch()
        self.total_lbl = QLabel(f"{val:.2f} €")
        self.total_lbl.setStyleSheet(f"color:{GREEN}; font-size:22px; font-weight:800;")
        sum_layout.addWidget(self.total_lbl)
        layout.addWidget(sum_frame)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓  Confirmar Devolução")
        btns.button(QDialogButtonBox.StandardButton.Ok).setStyleSheet(
            f"background:{GREEN}; color:white; border-radius:6px; padding:8px 16px; font-weight:700;")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setObjectName("btn_ghost")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _toggle_fine(self, checked):
        self.fine_applied = checked

    def get_fine(self):
        if self.is_overdue and hasattr(self, 'apply_fine_cb') and self.apply_fine_cb.isChecked():
            return self.fine_spin.value()
        return 0.0


class DashboardWidget(QWidget):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setStyleSheet(MAIN_STYLE)
        self._build_ui()

        # Refresh timer (every 30 seconds)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(30000)

        # Notification timer (every 60s check overdue / upcoming)
        self.notif_timer = QTimer(self)
        self.notif_timer.timeout.connect(self._check_notifications)
        self.notif_timer.start(60000)

        self._refresh()

    def _build_ui(self):
        main = QHBoxLayout(self)
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(0)

        # ── Left: active rentals ──
        left = QVBoxLayout()
        left.setContentsMargins(20, 20, 12, 20)
        left.setSpacing(14)

        # Header row
        hdr = QHBoxLayout()
        title = QLabel("📋  Alugueres Ativos")
        title.setObjectName("title_label")
        hdr.addWidget(title)
        hdr.addStretch()

        self.clock_lbl = QLabel()
        self.clock_lbl.setStyleSheet(f"color:{AQUA}; font-size:14px; font-weight:700;")
        hdr.addWidget(self.clock_lbl)

        new_btn = QPushButton("＋  Novo Aluguer")
        new_btn.setObjectName("btn_success")
        new_btn.clicked.connect(self._new_rental)
        hdr.addWidget(new_btn)
        left.addLayout(hdr)

        # Stats row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)
        self.stat_active = self._make_stat("Ativos", "0", "🔄")
        self.stat_today_val = self._make_stat("Receita Hoje", "0,00 €", "💶")
        self.stat_avail = self._make_stat("Disponíveis", "0", "✅")
        for s in [self.stat_active, self.stat_today_val, self.stat_avail]:
            stats_row.addWidget(s)
        left.addLayout(stats_row)

        # Rental list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background:transparent;")

        self.rental_container = QWidget()
        self.rental_container.setStyleSheet("background:transparent;")
        self.rental_list = QVBoxLayout(self.rental_container)
        self.rental_list.setSpacing(8)
        self.rental_list.setContentsMargins(0,0,0,0)
        self.rental_list.addStretch()

        scroll.setWidget(self.rental_container)
        left.addWidget(scroll)

        main.addLayout(left, stretch=1)

        # ── Right: availability panel ──
        right = QVBoxLayout()
        right.setContentsMargins(8, 20, 20, 20)
        right.setSpacing(10)

        self.avail_panel = AvailabilityPanel()
        right.addWidget(self.avail_panel)
        right.addStretch()
        main.addLayout(right)

        # Clock timer
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self._update_clock)
        self.clock_timer.start(1000)
        self._update_clock()

    def _make_stat(self, label, value, icon):
        frame = QFrame()
        frame.setObjectName("stat_card")
        frame.setMinimumHeight(80)
        v = QVBoxLayout(frame)
        v.setContentsMargins(14, 10, 14, 10)
        v.setSpacing(2)

        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size:18px;")
        top.addWidget(icon_lbl)
        top.addStretch()
        lbl = QLabel(label.upper())
        lbl.setStyleSheet(f"font-size:9px; color:{AQUA}; font-weight:700; letter-spacing:1.5px;")
        top.addWidget(lbl)
        v.addLayout(top)

        val_lbl = QLabel(value)
        val_lbl.setObjectName("value_large")
        val_lbl.setStyleSheet(f"font-size:22px; font-weight:800; color:{WHITE};")
        v.addWidget(val_lbl)

        frame._val_lbl = val_lbl
        return frame

    def _update_clock(self):
        now = QDateTime.currentDateTime()
        self.clock_lbl.setText(now.toString("ddd, dd MMM   HH:mm:ss"))

    def _refresh(self):
        rentals = db.get_active_rentals()

        # Clear existing cards (except stretch)
        while self.rental_list.count() > 1:
            item = self.rental_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if rentals:
            for r in rentals:
                card = RentalCard(r)
                card.return_requested.connect(self._handle_return)
                self.rental_list.insertWidget(self.rental_list.count() - 1, card)
        else:
            empty = QLabel("Nenhum aluguer ativo de momento. ⚓")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty.setStyleSheet(f"color:{GRAY}; font-size:14px; padding:40px;")
            self.rental_list.insertWidget(0, empty)

        # Stats
        self.stat_active._val_lbl.setText(str(len(rentals)))

        from datetime import date
        today = str(date.today())
        day_rentals = db.get_rentals_by_date_range(today, today)
        total_today = sum(r.get('total_value') or 0 for r in day_rentals)
        self.stat_today_val._val_lbl.setText(f"{total_today:.2f} €")

        all_items = db.get_inventory(status="disponivel")
        self.stat_avail._val_lbl.setText(str(len(all_items)))

        self.avail_panel.refresh()

        # Update countdowns
        for i in range(self.rental_list.count() - 1):
            w = self.rental_list.itemAt(i).widget()
            if isinstance(w, RentalCard):
                w._update_countdown()

    def _new_rental(self):
        dlg = RentalDialog(self.user, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, "Aluguer Registado",
                f"✅ Aluguer registado com sucesso!\n\n"
                f"💶 Total: {dlg.total_value:.2f} €\n"
                f"🔑 ID: #{dlg.rental_id}")
            self._refresh()

    def _handle_return(self, rental):
        dlg = ReturnDialog(rental, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            fine = dlg.get_fine()
            fine_applied = 1 if fine > 0 else 0
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            db.close_rental(rental['id'], now, fine, fine_applied)
            total = (rental.get('total_value') or 0) + fine

            QMessageBox.information(self, "Devolução Confirmada",
                f"✅ Devolução registada!\n\n"
                f"🛶 {rental['item_name']}\n"
                f"💶 Aluguer: {rental.get('total_value',0):.2f} €"
                + (f"\n⚠️ Multa: {fine:.2f} €" if fine > 0 else "")
                + f"\n🏁 Total: {total:.2f} €")
            self._refresh()

    def _check_notifications(self):
        rentals = db.get_active_rentals()
        for r in rentals:
            try:
                expected = datetime.strptime(r['expected_return'], "%Y-%m-%d %H:%M:%S")
                now = datetime.now()
                diff = (expected - now).total_seconds()
                if 0 < diff <= 900:  # 15 minutes
                    mins = int(diff // 60)
                    QMessageBox.warning(self, "⏰ Aviso de Retorno",
                        f"A embarcação <b>{r['item_name']}</b> deve regressar em {mins} minutos!\n"
                        f"Cliente: {r['client_name']}")
            except Exception:
                pass
