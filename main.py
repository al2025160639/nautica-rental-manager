import sys
import os

# Ensure the app directory is in the path
sys.path.insert(0, os.path.dirname(__file__))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from modules import database as db
from modules.login_window import LoginWindow
from modules.main_window import MainWindow


def main():
    # High-DPI support
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")

    app = QApplication(sys.argv)
    app.setApplicationName("Náutica — Gestão de Alugueres")
    app.setOrganizationName("Nautica")

    # Default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Init DB
    db.init_db()

    # Login
    login = LoginWindow()
    if login.exec() != LoginWindow.DialogCode.Accepted or not login.user:
        sys.exit(0)

    user = login.user

    # Main window
    main_win = MainWindow(user)
    main_win.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
