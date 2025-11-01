import sys
import hashlib
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.database import conn


class EmployeeAuthWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Авторизация сотрудника")
        self.setFixedSize(400, 350)
        self.setStyleSheet("""
            QMainWindow {
                background: #f8f9fa;
            }
            QLabel {
                color: #2c3e50;
                font-weight: bold;
            }
            QLineEdit {
                border: 2px solid #bdc3c7;
                border-radius: 6px;
                padding: 10px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        title = QLabel("Авторизация сотрудника")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        layout.addSpacing(20)

        layout.addWidget(QLabel("Логин:"))
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин сотрудника")
        layout.addWidget(self.login_input)

        layout.addWidget(QLabel("Пароль:"))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        layout.addSpacing(20)

        self.login_btn = QPushButton("🔐 Войти как сотрудник")
        self.login_btn.clicked.connect(self.check_employee_auth)
        layout.addWidget(self.login_btn)

    def check_employee_auth(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        try:
            cursor = conn.cursor()
            password_hash = hashlib.sha256(password.encode()).hexdigest()

            # Проверяем только сотрудников (не админов)
            cursor.execute("""
                SELECT id_staff, name, login, role 
                FROM staff 
                WHERE login = %s AND password_hash = %s AND role != 'admin'
            """, (login, password_hash))

            result = cursor.fetchone()
            cursor.close()

            if result:
                staff_id, name, login, role = result
                from auth_registr.employee_auth import EmployeePanel
                self.employee_panel = EmployeePanel(staff_id, name, role)
                self.employee_panel.show()
                self.hide()
            else:
                QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль\nили у вас нет доступа")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")