from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QFrame, QWidget)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QPixmap, QColor, QPainter, QBrush, QLinearGradient
from modules.styles import LOGIN_STYLE, AQUA, NAVY, NAVY2, WHITE, GRAY, RED
from modules import database as db


class LoginWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Náutica — Acesso")
        self.setFixedSize(420, 560)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet(LOGIN_STYLE)
        self.user = None
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        # Background gradient card
        self.card = QFrame()
        self.card.setObjectName("login_card")
        self.card.setFixedSize(400, 530)
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(16)

        # ── Logo / Icon area ──
        icon_row = QHBoxLayout()
        icon_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl = QLabel("⚓")
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet(f"font-size: 54px; color: {AQUA}; background: transparent;")
        icon_row.addWidget(icon_lbl)
        card_layout.addLayout(icon_row)

        title = QLabel("Náutica")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 28px; font-weight: 800; color: {WHITE}; "
                            f"background: transparent; letter-spacing: 3px;")
        card_layout.addWidget(title)

        sub = QLabel("Sistema de Gestão de Alugueres")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet(f"font-size: 12px; color: {GRAY}; background: transparent;")
        card_layout.addWidget(sub)

        card_layout.addSpacing(20)

        # ── Code input ──
        code_lbl = QLabel("CÓDIGO DE ACESSO")
        code_lbl.setStyleSheet(f"font-size: 10px; color: {AQUA}; font-weight: 700; "
                               f"letter-spacing: 2px; background: transparent;")
        card_layout.addWidget(code_lbl)

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("• • • •")
        self.code_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.code_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.code_input.setFixedHeight(52)
        self.code_input.setMaxLength(10)
        self.code_input.returnPressed.connect(self._do_login)
        card_layout.addWidget(self.code_input)

        # ── Error label ──
        self.error_lbl = QLabel("")
        self.error_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_lbl.setStyleSheet(f"color: {RED}; font-size: 12px; background: transparent;")
        self.error_lbl.setFixedHeight(20)
        card_layout.addWidget(self.error_lbl)

        # ── Numpad ──
        numpad_frame = QFrame()
        numpad_frame.setStyleSheet("background: transparent;")
        numpad = QVBoxLayout(numpad_frame)
        numpad.setSpacing(8)

        digits = [['1','2','3'],['4','5','6'],['7','8','9'],['⌫','0','✓']]
        for row_d in digits:
            row_w = QHBoxLayout()
            row_w.setSpacing(8)
            for d in row_d:
                btn = QPushButton(d)
                btn.setFixedSize(80, 52)
                if d == '✓':
                    btn.setStyleSheet(f"background:{AQUA}; color:white; font-size:18px; "
                                      f"font-weight:700; border-radius:8px;")
                    btn.clicked.connect(self._do_login)
                elif d == '⌫':
                    btn.setStyleSheet(f"background:rgba(255,255,255,0.08); color:white; "
                                      f"font-size:16px; border-radius:8px;")
                    btn.clicked.connect(self._backspace)
                else:
                    btn.setStyleSheet(f"background:rgba(255,255,255,0.08); color:white; "
                                      f"font-size:16px; font-weight:600; border-radius:8px;")
                    btn.clicked.connect(lambda _, x=d: self._append_digit(x))
                row_w.addWidget(btn)
            numpad.addLayout(row_w)

        card_layout.addWidget(numpad_frame)
        card_layout.addStretch()

        hint = QLabel("Staff: 1234  |  Demo: 0001")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setStyleSheet(f"color: rgba(141,164,184,0.5); font-size: 10px; background: transparent;")
        card_layout.addWidget(hint)

        outer.addWidget(self.card, alignment=Qt.AlignmentFlag.AlignCenter)

    def _append_digit(self, d):
        self.code_input.setText(self.code_input.text() + d)
        self.error_lbl.setText("")

    def _backspace(self):
        t = self.code_input.text()
        self.code_input.setText(t[:-1])
        self.error_lbl.setText("")

    def _do_login(self):
        code = self.code_input.text().strip()
        user = db.authenticate(code)
        if user:
            self.user = user
            self.accept()
        else:
            self.error_lbl.setText("❌  Código inválido. Tente novamente.")
            self.code_input.clear()

    def paintEvent(self, event):
        # Subtle outer shadow
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor(0, 0, 0, 80)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect().adjusted(10, 10, -10, -10), 16, 16)
