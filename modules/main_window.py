from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                             QLabel, QPushButton, QFrame, QStackedWidget,
                             QSizePolicy, QMessageBox)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QPixmap, QColor, QPainter, QBrush, QLinearGradient
from modules.styles import (MAIN_STYLE, NAVY, NAVY2, AQUA, AQUA2, WHITE,
                             GRAY, GRAY2, DARK, GREEN, ORANGE, RED)
from modules.dashboard import DashboardWidget
from modules.inventory_panel import InventoryWidget
from modules.prices_panel import PricesWidget
from modules.reports_panel import ReportsWidget
from modules.staff_panel import StaffWidget


NAV_ITEMS = [
    ("dashboard",  "🏠  Dashboard",    True),
    ("inventory",  "📦  Inventário",   True),
    ("prices",     "💶  Preços",       True),
    ("reports",    "📊  Relatórios",   True),
    ("staff",      "⚙️  Staff",        False),  # staff only
]


class MainWindow(QMainWindow):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.is_staff = user['role'] == 'staff'
        self.setWindowTitle(f"Náutica — {user['name']}")
        self.setMinimumSize(1100, 720)
        self.setStyleSheet(MAIN_STYLE)

        self._nav_buttons = {}
        self._current_page = None
        self._build_ui()
        self._navigate("dashboard")

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── SIDEBAR ──
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Brand header
        brand = QFrame()
        brand.setStyleSheet(f"background:{DARK}; border-bottom:1px solid rgba(0,180,216,0.2);")
        brand.setFixedHeight(72)
        brand_layout = QVBoxLayout(brand)
        brand_layout.setContentsMargins(16, 0, 16, 0)

        brand_title = QLabel("⚓ NÁUTICA")
        brand_title.setStyleSheet(f"color:{WHITE}; font-size:16px; font-weight:800; "
                                   f"letter-spacing:3px;")
        brand_subtitle = QLabel("Gestão de Alugueres")
        brand_subtitle.setStyleSheet(f"color:{GRAY}; font-size:10px; letter-spacing:1px;")
        brand_layout.addWidget(brand_title)
        brand_layout.addWidget(brand_subtitle)
        sidebar_layout.addWidget(brand)

        # User info
        user_card = QFrame()
        user_card.setStyleSheet(f"background:rgba(0,180,216,0.1); "
                                 f"border-bottom:1px solid rgba(0,180,216,0.15);")
        user_card.setFixedHeight(64)
        uc_layout = QHBoxLayout(user_card)
        uc_layout.setContentsMargins(16, 8, 16, 8)
        uc_layout.setSpacing(10)

        avatar = QLabel("👷" if not self.is_staff else "👑")
        avatar.setStyleSheet("font-size:22px;")
        uc_layout.addWidget(avatar)

        user_info = QVBoxLayout()
        user_info.setSpacing(1)
        name_lbl = QLabel(self.user['name'])
        name_lbl.setStyleSheet(f"color:{WHITE}; font-size:12px; font-weight:700;")
        role_lbl = QLabel("Staff" if self.is_staff else "Colaborador")
        role_lbl.setStyleSheet(f"color:{AQUA}; font-size:10px; letter-spacing:1px;")
        user_info.addWidget(name_lbl)
        user_info.addWidget(role_lbl)
        uc_layout.addLayout(user_info)
        sidebar_layout.addWidget(user_card)

        sidebar_layout.addSpacing(8)

        # Nav items
        for key, label, all_access in NAV_ITEMS:
            if not all_access and not self.is_staff:
                continue
            btn = QPushButton(label)
            btn.setObjectName("sidebar")
            btn.setFixedHeight(44)
            btn.clicked.connect(lambda _, k=key: self._navigate(k))
            self._nav_buttons[key] = btn
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        # Logout
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color:rgba(255,255,255,0.06);")
        sidebar_layout.addWidget(sep)

        logout_btn = QPushButton("🚪  Terminar Sessão")
        logout_btn.setFixedHeight(44)
        logout_btn.setStyleSheet(f"background:transparent; color:{GRAY}; text-align:left; "
                                  f"padding-left:20px; border:none; font-size:13px;")
        logout_btn.clicked.connect(self._logout)
        sidebar_layout.addWidget(logout_btn)
        sidebar_layout.addSpacing(8)

        root.addWidget(sidebar)

        # ── MAIN CONTENT ──
        self.stack = QStackedWidget()
        self.stack.setStyleSheet(f"background:{NAVY};")

        # Create panels
        self._panels = {}
        self._panels["dashboard"]  = DashboardWidget(self.user)
        self._panels["inventory"]  = InventoryWidget(self.user)
        self._panels["prices"]     = PricesWidget(self.user)
        self._panels["reports"]    = ReportsWidget(self.user)
        if self.is_staff:
            self._panels["staff"]  = StaffWidget(self.user)

        for panel in self._panels.values():
            self.stack.addWidget(panel)

        root.addWidget(self.stack, stretch=1)

    def _navigate(self, key):
        if key not in self._panels:
            return

        # Update active button
        for k, btn in self._nav_buttons.items():
            btn.setProperty("active", k == key)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        self.stack.setCurrentWidget(self._panels[key])
        self._current_page = key

    def _logout(self):
        from modules.login_window import LoginWindow
        self.close()
        login = LoginWindow()
        if login.exec() == LoginWindow.DialogCode.Accepted and login.user:
            new_main = MainWindow(login.user)
            new_main.show()
            self._new_main = new_main  # keep reference
