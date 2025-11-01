import sys
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox,
                             QFormLayout, QGroupBox, QTabWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.database import conn


class GuestLoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Вход для гостя")
        self.setFixedSize(500, 400)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        title = QLabel("Вход для гостя")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)

        layout.addSpacing(20)

        # Создаем вкладки для разных способов входа
        self.tabs = QTabWidget()

        # Вкладка для входа по email
        self.email_tab = QWidget()
        self.setup_email_tab()
        self.tabs.addTab(self.email_tab, "📧 По Email")

        # Вкладка для входа по телефону
        self.phone_tab = QWidget()
        self.setup_phone_tab()
        self.tabs.addTab(self.phone_tab, "📱 По Телефону")

        layout.addWidget(self.tabs)
        layout.addSpacing(20)

        # Кнопка возврата к регистрации
        self.back_btn = QPushButton("Назад к регистрации")
        self.back_btn.clicked.connect(self.open_registry_window)
        layout.addWidget(self.back_btn)

        layout.addStretch()

    def setup_email_tab(self):
        """Настройка вкладки для входа по email"""
        layout = QVBoxLayout()
        self.email_tab.setLayout(layout)

        form_group = QGroupBox("Вход по Email")
        form_layout = QFormLayout()
        form_group.setLayout(form_layout)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("example@mail.com")
        form_layout.addRow("Email:", self.email_input)

        layout.addWidget(form_group)
        layout.addSpacing(10)

        # Кнопка входа по email
        self.email_login_btn = QPushButton("Войти по Email")
        self.email_login_btn.clicked.connect(self.login_by_email)
        layout.addWidget(self.email_login_btn)

    def setup_phone_tab(self):
        """Настройка вкладки для входа по телефону"""
        layout = QVBoxLayout()
        self.phone_tab.setLayout(layout)

        form_group = QGroupBox("Вход по Телефону")
        form_layout = QFormLayout()
        form_group.setLayout(form_layout)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("+7 XXX XXX-XX-XX")
        form_layout.addRow("Телефон:", self.phone_input)

        layout.addWidget(form_group)
        layout.addSpacing(10)

        # Кнопка входа по телефону
        self.phone_login_btn = QPushButton("Войти по Телефону")
        self.phone_login_btn.clicked.connect(self.login_by_phone)
        layout.addWidget(self.phone_login_btn)

    def login_by_email(self):
        """Вход для зарегистрированного гостя по email"""
        email = self.email_input.text().strip()

        if not email:
            QMessageBox.warning(self, "Ошибка", "Введите email")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_guest, name FROM guests WHERE email = %s", (email,))
            guest_data = cursor.fetchone()
            cursor.close()

            if guest_data:
                guest_id, name = guest_data
                # Открываем панель гостя
                self.open_guest_panel(guest_id, name)
            else:
                QMessageBox.critical(self, "Ошибка", "Гость с таким email не найден")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка входа: {e}")

    def login_by_phone(self):
        """Вход для зарегистрированного гостя по телефону"""
        phone_num = self.phone_input.text().strip()

        if not phone_num:
            QMessageBox.warning(self, "Ошибка", "Введите номер телефона")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_guest, name FROM guests WHERE phone_num = %s", (phone_num,))
            guest_data = cursor.fetchone()
            cursor.close()

            if guest_data:
                guest_id, name = guest_data
                # Открываем панель гостя
                self.open_guest_panel(guest_id, name)
            else:
                QMessageBox.critical(self, "Ошибка", "Гость с таким номером телефона не найден")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка входа: {e}")

    def open_guest_panel(self, guest_id, name):
        """Открываем панель гостя после успешного входа"""
        from views.guest_panel import GuestPanel
        self.guest_panel = GuestPanel(guest_id, name)
        self.guest_panel.show()
        self.hide()

    def open_registry_window(self):
        """Возвращаемся к окну регистрации"""
        from auth_registr.guest_registr import GuestRegistrWindow
        self.guest_registr = GuestRegistrWindow()
        self.guest_registr.show()
        self.hide()