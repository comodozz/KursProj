import sys
import re
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox,
                             QFormLayout, QGroupBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.database import conn


class GuestRegistrWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Регистрация гостя")
        self.setFixedSize(500, 450)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        title = QLabel("Регистрация нового гостя")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)

        layout.addSpacing(20)

        # Форма регистрации
        form_group = QGroupBox("Заполните данные для регистрации")
        form_layout = QFormLayout()
        form_group.setLayout(form_layout)

        self.guest_name = QLineEdit()
        self.guest_name.setPlaceholderText("Иванов Иван Иванович")
        form_layout.addRow("ФИО:", self.guest_name)

        self.guest_phone = QLineEdit()
        self.guest_phone.setPlaceholderText("+79991234567")
        form_layout.addRow("Телефон:", self.guest_phone)

        self.guest_email = QLineEdit()
        self.guest_email.setPlaceholderText("ivanov@example.com")
        form_layout.addRow("Email:", self.guest_email)

        layout.addWidget(form_group)

        layout.addSpacing(20)

        # Кнопка регистрации
        self.register_btn = QPushButton("Зарегистрироваться")
        self.register_btn.clicked.connect(self.register_guest)
        layout.addWidget(self.register_btn)

        layout.addSpacing(10)

        # Кнопка перехода к входу
        self.login_btn = QPushButton("Уже есть аккаунт? Войти")
        self.login_btn.clicked.connect(self.open_guest_login)
        layout.addWidget(self.login_btn)

        layout.addStretch()

    def register_guest(self):
        """Регистрация нового гостя"""
        name = self.guest_name.text().strip()
        phone = self.guest_phone.text().strip()
        email = self.guest_email.text().strip()

        if not all([name, phone, email]):
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        if not re.match(r'^[0-9]{10,15}$', phone):
            QMessageBox.warning(self, "Ошибка", "Неверный формат телефона")
            return

        if not re.match(r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', email):
            QMessageBox.warning(self, "Ошибка", "Неверный формат email")
            return

        try:
            cursor = conn.cursor()

            # Проверяем, нет ли уже гостя с таким email или телефоном
            cursor.execute("SELECT id_guest FROM guests WHERE email = %s OR phone_num = %s", (email, phone))
            existing_guest = cursor.fetchone()

            if existing_guest:
                QMessageBox.warning(self, "Ошибка", "Гость с таким email или телефоном уже зарегистрирован")
                return

            # Регистрируем нового гостя
            cursor.execute("""
                INSERT INTO guests (name, phone_num, email, created_at) 
                VALUES (%s, %s, %s, NOW())
                RETURNING id_guest
            """, (name, phone, email))

            guest_id = cursor.fetchone()[0]
            conn.commit()  # Не забудьте закоммитить изменения

            QMessageBox.information(self, "Успех",
                                    f"Регистрация завершена!\nВаш ID гостя: {guest_id}")

            # Очищаем поля после успешной регистрации
            self.guest_name.clear()
            self.guest_phone.clear()
            self.guest_email.clear()

            # ОТКРЫВАЕМ ПАНЕЛЬ ГОСТЯ ПОСЛЕ УСПЕШНОЙ РЕГИСТРАЦИИ
            self.open_guest_panel(guest_id, name)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка регистрации: {e}")

    def open_guest_panel(self, guest_id, name):
        """Открываем панель гостя после успешного входа"""
        from views.guest_panel import GuestPanel
        self.guest_panel = GuestPanel(guest_id, name)
        self.guest_panel.show()
        self.hide()

    def open_guest_login(self):
        from auth_registr.guest_login import GuestLoginWindow
        self.guest_login = GuestLoginWindow()
        self.guest_login.show()
        self.hide()