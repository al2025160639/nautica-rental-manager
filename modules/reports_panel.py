from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QFrame, QTabWidget, QHeaderView, QDateEdit,
                             QComboBox, QSizePolicy, QScrollArea)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor
from modules.styles import (MAIN_STYLE, AQUA, WHITE, GREEN, ORANGE, RED,
                             GRAY, NAVY2, DARK)
from modules import database as db
from datetime import date, timedelta, datetime


CAT_ICONS = {"kayak": "🚣", "gaivota": "🛶", "sup": "🏄"}
STAT_STYLE = f"font-size:22px; font-weight:800; color:#FFFFFF;"
CAP_STYLE  = f"font-size:10px; font-weight:700; letter-spacing:1.5px;"


def week_bounds():
    today = date.today()
    start = today - timedelta(days=today.weekday())
    end   = today
    return str(start), str(end)


def month_bounds():
    today = date.today()
    start = today.replace(day=1)
    return str(start), str(today)


class SummaryCard(QFrame):
    def __init__(self, label, value, color, icon="", parent=None):
        super().__init__(parent)
        self.setObjectName("stat_card")
        self.setMinimumHeight(90)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setStyleSheet("font-size:20px;")
        top.addWidget(icon_lbl)
        top.addStretch()
        lbl = QLabel(label.upper())
        lbl.setStyleSheet(f"{CAP_STYLE} color:{color};")
        top.addWidget(lbl)
        layout.addLayout(top)

        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(STAT_STYLE)
        layout.addWidget(val_lbl)
        self._val_lbl = val_lbl
        self._color = color

    def set_value(self, value):
        self._val_lbl.setText(value)


class RentalsTable(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "DATA", "EMBARCAÇÃO", "CATEGORIA", "CLIENTE",
            "INÍCIO", "RETORNO", "VALOR", "MULTA"
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def load(self, rentals):
        self.table.setRowCount(len(rentals))
        for row, r in enumerate(rentals):
            created = r.get('created_at', '')[:10]
            cat = r.get('category', '')
            cat_str = f"{CAT_ICONS.get(cat,'')} {cat}"

            self.table.setItem(row, 0, QTableWidgetItem(created))
            self.table.setItem(row, 1, QTableWidgetItem(r.get('item_name', '—')))
            self.table.setItem(row, 2, QTableWidgetItem(cat_str))
            self.table.setItem(row, 3, QTableWidgetItem(r.get('client_name', '—')))

            start = r.get('start_time', '')[:16].replace('-','/')
            ret   = r.get('expected_return', '')[:16].replace('-','/')
            self.table.setItem(row, 4, QTableWidgetItem(start))
            self.table.setItem(row, 5, QTableWidgetItem(ret))

            val = r.get('total_value') or 0
            val_item = QTableWidgetItem(f"{val:.2f} €")
            val_item.setForeground(QColor(GREEN))
            self.table.setItem(row, 6, val_item)

            fine = r.get('fine') or 0
            fine_item = QTableWidgetItem(f"{fine:.2f} €" if fine else "—")
            if fine:
                fine_item.setForeground(QColor(RED))
            self.table.setItem(row, 7, fine_item)

            self.table.setRowHeight(row, 38)


class ReportsWidget(QWidget):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.is_staff = user['role'] == 'staff'
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        self._refresh_day()
        self._refresh_week()
        if self.is_staff:
            self._refresh_month()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        title = QLabel("📊  Relatórios & Histórico")
        title.setObjectName("title_label")
        layout.addWidget(title)

        tabs = QTabWidget()
        layout.addWidget(tabs)

        # ── Day tab ──
        self.day_tab = QWidget()
        self._build_period_tab(self.day_tab, "day")
        tabs.addTab(self.day_tab, "📅  Hoje")

        # ── Week tab ──
        self.week_tab = QWidget()
        self._build_period_tab(self.week_tab, "week")
        tabs.addTab(self.week_tab, "📆  Esta Semana")

        # ── Month tab (staff only) ──
        if self.is_staff:
            self.month_tab = QWidget()
            self._build_period_tab(self.month_tab, "month")
            tabs.addTab(self.month_tab, "🗓  Este Mês")

            # ── Custom range tab ──
            self.custom_tab = QWidget()
            self._build_custom_tab()
            tabs.addTab(self.custom_tab, "🔍  Personalizado")

    def _build_period_tab(self, tab, period):
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(12)

        # Summary row
        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)

        s_total   = SummaryCard("Total Alugueres", "0", AQUA, "🔄")
        s_receita = SummaryCard("Receita Total", "0,00 €", GREEN, "💶")
        s_multas  = SummaryCard("Multas", "0,00 €", RED, "⚠️")
        s_kayak   = SummaryCard("Kayaks", "0,00 €", "#90CAF9", "🚣")
        s_gaivota = SummaryCard("Gaivotas", "0,00 €", "#A5D6A7", "🛶")
        s_sup     = SummaryCard("SUP", "0,00 €", "#FFE082", "🏄")

        for s in [s_total, s_receita, s_multas, s_kayak, s_gaivota, s_sup]:
            stats_row.addWidget(s)
        layout.addLayout(stats_row)

        # Table
        table_w = RentalsTable()
        layout.addWidget(table_w)

        # Store references
        tab._stats = {
            "total": s_total, "receita": s_receita, "multas": s_multas,
            "kayak": s_kayak, "gaivota": s_gaivota, "sup": s_sup,
        }
        tab._table = table_w
        tab._period = period

    def _build_custom_tab(self):
        layout = QVBoxLayout(self.custom_tab)
        layout.setContentsMargins(0, 12, 0, 0)
        layout.setSpacing(12)

        # Date pickers
        picker_row = QHBoxLayout()
        picker_row.addWidget(QLabel("De:"))
        self.from_date = QDateEdit(QDate.currentDate().addDays(-30))
        self.from_date.setCalendarPopup(True)
        self.from_date.setDisplayFormat("dd/MM/yyyy")
        picker_row.addWidget(self.from_date)

        picker_row.addWidget(QLabel("Até:"))
        self.to_date = QDateEdit(QDate.currentDate())
        self.to_date.setCalendarPopup(True)
        self.to_date.setDisplayFormat("dd/MM/yyyy")
        picker_row.addWidget(self.to_date)

        search_btn = QPushButton("🔍  Pesquisar")
        search_btn.clicked.connect(self._refresh_custom)
        picker_row.addWidget(search_btn)
        picker_row.addStretch()
        layout.addLayout(picker_row)

        # Stats
        stats_row = QHBoxLayout()
        self.cust_total   = SummaryCard("Total", "0", AQUA, "🔄")
        self.cust_receita = SummaryCard("Receita", "0,00 €", GREEN, "💶")
        self.cust_multas  = SummaryCard("Multas", "0,00 €", RED, "⚠️")
        for s in [self.cust_total, self.cust_receita, self.cust_multas]:
            stats_row.addWidget(s)
        stats_row.addStretch()
        layout.addLayout(stats_row)

        self.cust_table = RentalsTable()
        layout.addWidget(self.cust_table)

    def _load_tab(self, tab, start, end):
        rentals = db.get_rentals_by_date_range(start, end)
        summary = db.get_summary_by_category(start, end)

        total_count = len(rentals)
        total_val   = sum(r.get('total_value') or 0 for r in rentals)
        total_fine  = sum(r.get('fine') or 0 for r in rentals)

        tab._stats["total"].set_value(str(total_count))
        tab._stats["receita"].set_value(f"{total_val:.2f} €")
        tab._stats["multas"].set_value(f"{total_fine:.2f} €")

        cat_vals = {row['category']: row['total_value'] or 0 for row in summary}
        for cat in ["kayak", "gaivota", "sup"]:
            tab._stats[cat].set_value(f"{cat_vals.get(cat,0):.2f} €")

        tab._table.load(rentals)

    def _refresh_day(self):
        today = str(date.today())
        self._load_tab(self.day_tab, today, today)

    def _refresh_week(self):
        s, e = week_bounds()
        self._load_tab(self.week_tab, s, e)

    def _refresh_month(self):
        s, e = month_bounds()
        self._load_tab(self.month_tab, s, e)

    def _refresh_custom(self):
        start = self.from_date.date().toString("yyyy-MM-dd")
        end   = self.to_date.date().toString("yyyy-MM-dd")
        rentals = db.get_rentals_by_date_range(start, end)
        total_val  = sum(r.get('total_value') or 0 for r in rentals)
        total_fine = sum(r.get('fine') or 0 for r in rentals)
        self.cust_total.set_value(str(len(rentals)))
        self.cust_receita.set_value(f"{total_val:.2f} €")
        self.cust_multas.set_value(f"{total_fine:.2f} €")
        self.cust_table.load(rentals)
