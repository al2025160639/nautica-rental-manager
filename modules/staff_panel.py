from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QDialog, QFormLayout, QLineEdit, QComboBox,
                             QDialogButtonBox, QMessageBox, QHeaderView, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from modules.styles import MAIN_STYLE, AQUA, WHITE, GREEN, RED, GRAY, ORANGE
from modules import database as db


class UserDialog(QDialog):
    def __init__(self, user_data=None, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.setWindowTitle("Editar Utilizador" if user_data else "Novo Utilizador")
        self.setMinimumWidth(380)
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        if user_data:
            self._populate(user_data)

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("👤  " + ("Editar" if self.user_data else "Novo Utilizador"))
        title.setStyleSheet(f"font-size:18px; font-weight:700; color:{WHITE};")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet(f"color:{AQUA}; font-weight:600; font-size:11px; letter-spacing:1px;")
            return l

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Nome completo")
        form.addRow(lbl("NOME"), self.name_edit)

        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("Código único de acesso")
        form.addRow(lbl("CÓDIGO"), self.code_edit)

        self.role_combo = QComboBox()
        self.role_combo.addItems(["colaborador", "staff"])
        form.addRow(lbl("FUNÇÃO"), self.role_combo)

        layout.addLayout(form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("✓  Guardar")
        btns.accepted.connect(self._validate)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _populate(self, u):
        self.name_edit.setText(u['name'])
        self.code_edit.setText(u['code'])
        self.role_combo.setCurrentText(u['role'])

    def _validate(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Erro", "O nome é obrigatório.")
            return
        if not self.code_edit.text().strip():
            QMessageBox.warning(self, "Erro", "O código é obrigatório.")
            return
        self.accept()

    def get_data(self):
        return {
            "name": self.name_edit.text().strip(),
            "code": self.code_edit.text().strip(),
            "role": self.role_combo.currentText(),
        }


class StaffWidget(QWidget):
    def __init__(self, user, parent=None):
        super().__init__(parent)
        self.user = user
        self.setStyleSheet(MAIN_STYLE)
        self._build()
        self._refresh()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("⚙️  Gestão de Staff & Utilizadores")
        title.setObjectName("title_label")
        hdr.addWidget(title)
        hdr.addStretch()

        add_btn = QPushButton("＋  Novo Utilizador")
        add_btn.setObjectName("btn_success")
        add_btn.clicked.connect(self._add_user)
        hdr.addWidget(add_btn)
        layout.addLayout(hdr)

        # Info card
        info = QFrame()
        info.setObjectName("card")
        info_layout = QHBoxLayout(info)
        info_layout.setContentsMargins(16, 10, 16, 10)
        info_lbl = QLabel(
            "🔑  Os códigos são usados no ecrã de login. "
            "Staff tem acesso a inventário, preços, relatórios mensais e gestão de utilizadores."
        )
        info_lbl.setStyleSheet(f"color:{GRAY}; font-size:12px;")
        info_lbl.setWordWrap(True)
        info_layout.addWidget(info_lbl)
        layout.addWidget(info)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["NOME", "CÓDIGO", "FUNÇÃO", "AÇÕES"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def _refresh(self):
        users = db.get_all_users()
        self.table.setRowCount(len(users))
        for row, u in enumerate(users):
            self.table.setItem(row, 0, QTableWidgetItem(u['name']))
            self.table.setItem(row, 1, QTableWidgetItem(u['code']))

            role_item = QTableWidgetItem(u['role'].upper())
            role_item.setForeground(QColor(AQUA if u['role']=='staff' else GRAY))
            self.table.setItem(row, 2, role_item)

            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 2, 4, 2)
            action_layout.setSpacing(4)

            edit_btn = QPushButton("✏️")
            edit_btn.setFixedSize(30, 28)
            edit_btn.setStyleSheet(f"background:rgba(0,180,216,0.2); border-radius:4px; font-size:13px;")
            edit_btn.clicked.connect(lambda _, usr=u: self._edit_user(usr))
            action_layout.addWidget(edit_btn)

            if u['id'] != self.user['id']:
                del_btn = QPushButton("🗑️")
                del_btn.setFixedSize(30, 28)
                del_btn.setStyleSheet(f"background:rgba(231,76,60,0.2); border-radius:4px; font-size:13px;")
                del_btn.clicked.connect(lambda _, usr=u: self._delete_user(usr))
                action_layout.addWidget(del_btn)

            action_layout.addStretch()
            self.table.setCellWidget(row, 3, action_widget)
            self.table.setRowHeight(row, 44)

    def _add_user(self):
        dlg = UserDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            ok, msg = db.add_user(d['name'], d['code'], d['role'])
            if ok:
                self._refresh()
            else:
                QMessageBox.warning(self, "Erro", msg)

    def _edit_user(self, user_data):
        dlg = UserDialog(user_data=user_data, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            ok, msg = db.update_user(user_data['id'], d['name'], d['code'], d['role'])
            if ok:
                self._refresh()
            else:
                QMessageBox.warning(self, "Erro", msg)

    def _delete_user(self, user_data):
        reply = QMessageBox.question(self, "Remover Utilizador",
            f"Remover '{user_data['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            db.delete_user(user_data['id'])
            self._refresh()
