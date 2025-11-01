import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.database import conn


class AdminAuthWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Авторизация администратора")
        self.setFixedSize(400, 300)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Заголовок
        title = QLabel("Вход для администратора")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        # Поле логина
        layout.addWidget(QLabel("Логин:"))
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин")
        layout.addWidget(self.login_input)

        # Поле пароля
        layout.addWidget(QLabel("Пароль:"))
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        # Кнопка входа
        self.login_btn = QPushButton("Войти")
        self.login_btn.clicked.connect(self.check_admin_auth)
        layout.addWidget(self.login_btn)

    def check_admin_auth(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        try:
            # Проверяем логин и пароль в БД
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM admin
                WHERE login = %s AND password = %s
            """, (login, password))

            result = cursor.fetchone()
            cursor.close()

            if result:
                QMessageBox.information(self, "Успех", "Авторизация успешна!")
                self.open_admin_panel()
            else:
                QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка базы данных: {e}")

    def open_admin_panel(self):
        """Открываем главное окно приложения"""
        # Закрываем окно авторизации
        self.close()
        from views.admin_panel import AdminPanel
        self.main_window = AdminPanel()
        self.main_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AdminAuthWindow()
    window.show()
    sys.exit(app.exec())


