import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QPushButton, QLabel, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Ресторан 'Премиум' - Главное меню")
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2c0e04, stop:1 #f0974b);
            }
            QLabel {
                color: #f8f4e9;
                background: transparent;
                font-family: Arial;
            }
            QPushButton {
                background-color: #8B4513;
                color: #f8f4e9;
                border: 2px solid #D4AF37;
                border-radius: 8px;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                min-height: 40px;
                font-family: Arial;
            }
            QPushButton:hover {
                background-color: #A0522D;
                border: 2px solid #FFD700;
            }
            QPushButton:pressed {
                background-color: #654321;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Заголовок
        title = QLabel("Добро пожаловать в\nРесторан 'Премиум'")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #D4AF37; margin-bottom: 20px;")
        layout.addWidget(title)

        # Подзаголовок
        subtitle = QLabel("Выберите способ входа:")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("Arial", 16, QFont.Weight.Normal))
        subtitle.setStyleSheet("color: #f8f4e9; margin-bottom: 30px;")
        layout.addWidget(subtitle)

        layout.addSpacing(50)

        # Кнопка входа как гость
        btn_guest = QPushButton("🎉 Войти как гость")
        btn_guest.clicked.connect(self.open_guest_panel)
        btn_guest.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(btn_guest)

        layout.addSpacing(15)

        # Кнопка входа как сотрудник
        btn_employee = QPushButton("👨‍💼 Войти как сотрудник")
        btn_employee.clicked.connect(self.open_employee_auth)
        btn_employee.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(btn_employee)

        layout.addSpacing(15)

        # Кнопка входа как админ
        btn_admin = QPushButton("⚙️ Войти как администратор")
        btn_admin.clicked.connect(self.open_auth_window)
        btn_admin.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(btn_admin)

        layout.addStretch()

    def open_guest_panel(self):
        from auth_registr.guest_registr import GuestRegistrWindow
        self.guest_registr = GuestRegistrWindow()
        self.guest_registr.show()
        self.hide()

    def open_employee_auth(self):
        from auth_registr.employee_auth import EmployeeAuthWindow
        self.employee_auth = EmployeeAuthWindow()
        self.employee_auth.show()
        self.hide()

    def open_auth_window(self):
        from auth_registr.admin_auth import AdminAuthWindow
        self.admin_auth = AdminAuthWindow()
        self.admin_auth.show()
        self.hide()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Ресторан Премиум")
    window = MainWindow()
    window.showMaximized()  # Окно открывается на весь экран
    sys.exit(app.exec())


if __name__ == "__main__":
    main()