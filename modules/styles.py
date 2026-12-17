# ─── Color palette ───────────────────────────────────────────────────────────
# Ocean-inspired: deep navy, aqua accent, warm sand, crisp white
NAVY    = "#0D2137"
NAVY2   = "#162D47"
AQUA    = "#00B4D8"
AQUA2   = "#0096B7"
SAND    = "#E8DCC8"
SAND2   = "#D4C5A9"
WHITE   = "#FFFFFF"
OFFWHITE= "#F5F8FA"
GRAY    = "#8DA4B8"
GRAY2   = "#4A6278"
GREEN   = "#2ECC71"
ORANGE  = "#F39C12"
RED     = "#E74C3C"
DARK    = "#091624"

MAIN_STYLE = f"""
QMainWindow, QDialog {{
    background-color: {NAVY};
    color: {WHITE};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
}}

QWidget {{
    background-color: {NAVY};
    color: {WHITE};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
    font-size: 13px;
}}

/* ── SIDEBAR ── */
#sidebar {{
    background-color: {DARK};
    border-right: 1px solid {NAVY2};
    min-width: 200px;
    max-width: 200px;
}}

#sidebar QPushButton {{
    background: transparent;
    color: {GRAY};
    border: none;
    text-align: left;
    padding: 12px 20px;
    font-size: 13px;
    border-radius: 0;
}}
#sidebar QPushButton:hover {{
    background-color: {NAVY2};
    color: {WHITE};
}}
#sidebar QPushButton[active="true"] {{
    background-color: {AQUA};
    color: {WHITE};
    font-weight: bold;
}}

/* ── CARDS ── */
#card {{
    background-color: {NAVY2};
    border-radius: 10px;
    border: 1px solid rgba(0,180,216,0.15);
}}

#card_available {{
    background-color: rgba(46,204,113,0.12);
    border: 1px solid rgba(46,204,113,0.4);
    border-radius: 8px;
}}
#card_rented {{
    background-color: rgba(243,156,18,0.12);
    border: 1px solid rgba(243,156,18,0.4);
    border-radius: 8px;
}}
#card_unavailable {{
    background-color: rgba(231,76,60,0.12);
    border: 1px solid rgba(231,76,60,0.4);
    border-radius: 8px;
}}

/* ── STAT CARDS ── */
#stat_card {{
    background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
        stop:0 {NAVY2}, stop:1 rgba(0,150,183,0.3));
    border-radius: 12px;
    border: 1px solid rgba(0,180,216,0.25);
    padding: 4px;
}}

/* ── BUTTONS ── */
QPushButton {{
    background-color: {AQUA};
    color: {WHITE};
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
    font-size: 13px;
}}
QPushButton:hover {{
    background-color: {AQUA2};
}}
QPushButton:pressed {{
    background-color: #007A95;
}}
QPushButton:disabled {{
    background-color: {GRAY2};
    color: {GRAY};
}}

#btn_danger {{
    background-color: {RED};
}}
#btn_danger:hover {{
    background-color: #C0392B;
}}
#btn_success {{
    background-color: {GREEN};
}}
#btn_success:hover {{
    background-color: #27AE60;
}}
#btn_warning {{
    background-color: {ORANGE};
}}
#btn_warning:hover {{
    background-color: #D68910;
}}
#btn_ghost {{
    background: transparent;
    border: 1px solid {AQUA};
    color: {AQUA};
}}
#btn_ghost:hover {{
    background: rgba(0,180,216,0.15);
}}

/* ── INPUTS ── */
QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit, QTimeEdit {{
    background-color: {NAVY2};
    color: {WHITE};
    border: 1px solid {GRAY2};
    border-radius: 6px;
    padding: 7px 10px;
    font-size: 13px;
}}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {{
    border-color: {AQUA};
}}
QComboBox::drop-down {{
    border: none;
    width: 24px;
}}
QComboBox QAbstractItemView {{
    background-color: {NAVY2};
    color: {WHITE};
    selection-background-color: {AQUA};
    border: 1px solid {GRAY2};
}}

/* ── TABLES ── */
QTableWidget {{
    background-color: {NAVY2};
    color: {WHITE};
    gridline-color: rgba(255,255,255,0.06);
    border: none;
    border-radius: 8px;
    font-size: 12px;
}}
QTableWidget::item {{
    padding: 6px 10px;
}}
QTableWidget::item:selected {{
    background-color: rgba(0,180,216,0.25);
    color: {WHITE};
}}
QHeaderView::section {{
    background-color: {DARK};
    color: {AQUA};
    font-weight: 700;
    font-size: 11px;
    letter-spacing: 1px;
    padding: 8px 10px;
    border: none;
    border-bottom: 1px solid rgba(0,180,216,0.3);
    text-transform: uppercase;
}}
QTableWidget::item:alternate {{
    background-color: rgba(255,255,255,0.03);
}}

/* ── LABELS ── */
#title_label {{
    font-size: 22px;
    font-weight: 700;
    color: {WHITE};
}}
#section_label {{
    font-size: 15px;
    font-weight: 600;
    color: {AQUA};
}}
#caption {{
    font-size: 11px;
    color: {GRAY};
}}
#value_large {{
    font-size: 28px;
    font-weight: 700;
    color: {WHITE};
}}
#badge_green {{
    color: {GREEN};
    font-weight: 700;
    font-size: 11px;
}}
#badge_orange {{
    color: {ORANGE};
    font-weight: 700;
    font-size: 11px;
}}
#badge_red {{
    color: {RED};
    font-weight: 700;
    font-size: 11px;
}}

/* ── SCROLLBAR ── */
QScrollBar:vertical {{
    background: {DARK};
    width: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:vertical {{
    background: {GRAY2};
    border-radius: 3px;
    min-height: 20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}

QScrollBar:horizontal {{
    background: {DARK};
    height: 6px;
    border-radius: 3px;
}}
QScrollBar::handle:horizontal {{
    background: {GRAY2};
    border-radius: 3px;
}}

/* ── TABS ── */
QTabBar::tab {{
    background: {DARK};
    color: {GRAY};
    padding: 8px 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}}
QTabBar::tab:selected {{
    background: {AQUA};
    color: {WHITE};
    font-weight: 600;
}}
QTabWidget::pane {{
    border: 1px solid rgba(0,180,216,0.2);
    border-radius: 8px;
    background: {NAVY2};
}}

/* ── GROUPBOX ── */
QGroupBox {{
    border: 1px solid rgba(0,180,216,0.25);
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 8px;
    font-size: 12px;
    color: {AQUA};
    font-weight: 600;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}}

/* ── CHECKBOX / RADIO ── */
QCheckBox {{
    spacing: 8px;
    color: {WHITE};
}}
QCheckBox::indicator {{
    width: 16px; height: 16px;
    border-radius: 4px;
    border: 1px solid {GRAY2};
    background: {NAVY2};
}}
QCheckBox::indicator:checked {{
    background: {AQUA};
    border-color: {AQUA};
}}

/* ── PROGRESS ── */
QProgressBar {{
    background: {DARK};
    border-radius: 4px;
    border: none;
    height: 6px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: {AQUA};
    border-radius: 4px;
}}

/* ── SPLITTER ── */
QSplitter::handle {{
    background: rgba(255,255,255,0.05);
    width: 2px;
}}

/* ── MESSAGE BOX ── */
QMessageBox {{
    background-color: {NAVY2};
}}
QMessageBox QLabel {{
    color: {WHITE};
    font-size: 13px;
}}

/* ── TOOLTIP ── */
QToolTip {{
    background-color: {DARK};
    color: {WHITE};
    border: 1px solid {AQUA};
    border-radius: 4px;
    padding: 5px;
}}
"""

LOGIN_STYLE = f"""
QDialog, QWidget {{
    background-color: {NAVY};
    color: {WHITE};
    font-family: 'Segoe UI', 'Ubuntu', sans-serif;
}}
#login_card {{
    background-color: {NAVY2};
    border-radius: 16px;
    border: 1px solid rgba(0,180,216,0.3);
}}
QPushButton {{
    background-color: {AQUA};
    color: {WHITE};
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 700;
    font-size: 14px;
}}
QPushButton:hover {{ background-color: {AQUA2}; }}
QLineEdit {{
    background-color: {DARK};
    color: {WHITE};
    border: 1px solid {GRAY2};
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 15px;
    letter-spacing: 6px;
}}
QLineEdit:focus {{ border-color: {AQUA}; }}
"""
