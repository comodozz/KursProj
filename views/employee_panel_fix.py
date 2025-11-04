import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidget,
    QTableWidgetItem, QDialog, QStackedWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# Импорт подключения к базе данных
from database.database import conn


class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Авторизация сотрудника")
        self.setFixedSize(400, 250)
        self.user_data = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)

        # Заголовок
        title = QLabel("Вход в систему")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")

        # Поля ввода
        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин")
        self.login_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
            }
        """)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
            }
        """)

        # Кнопка входа
        self.login_btn = QPushButton("Войти")
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        self.login_btn.clicked.connect(self.authenticate)

        layout.addWidget(title)
        layout.addWidget(QLabel("Логин:"))
        layout.addWidget(self.login_input)
        layout.addWidget(QLabel("Пароль:"))
        layout.addWidget(self.password_input)
        layout.addSpacing(20)
        layout.addWidget(self.login_btn)

        self.setLayout(layout)

    def authenticate(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_staff, name, post, login, password 
                FROM staff 
                WHERE login = %s AND password = %s
            """, (login, password))

            staff_data = cursor.fetchone()
            cursor.close()

            if staff_data:
                self.user_data = {
                    'id': staff_data[0],
                    'name': staff_data[1],
                    'post': staff_data[2],
                    'login': staff_data[3],
                    'password': staff_data[4]
                }

                if self.user_data['post'] not in ['повар', 'официант']:
                    QMessageBox.critical(self, "Ошибка", "Недостаточно прав для доступа к системе")
                    return

                QMessageBox.information(self, "Успех", f"Добро пожаловать, {self.user_data['name']}!")
                self.accept()
            else:
                QMessageBox.critical(self, "Ошибка", "Неверный логин или пароль")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка авторизации: {e}")


class CookPanel(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.init_ui()
        self.load_orders()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(f"Панель повара - {self.user_data['name']}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(6)
        self.orders_table.setHorizontalHeaderLabels([
            "ID заказа", "Дата", "Гость", "Блюда", "Количество", "Статус"
        ])

        self.complete_btn = QPushButton("Завершить приготовление")
        self.complete_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #219a52;
            }
        """)
        self.complete_btn.clicked.connect(self.complete_order)

        self.refresh_btn = QPushButton("Обновить")
        self.refresh_btn.clicked.connect(self.load_orders)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.complete_btn)
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)
        layout.addWidget(self.orders_table)
        self.setLayout(layout)

    def load_orders(self):
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT o.id_order, o.order_date, g.name, 
                       d.name, od.quantity, o.status
                FROM orders o
                JOIN guests g ON o.id_guest = g.id_guest
                JOIN order_details od ON o.id_order = od.id_order
                JOIN dishes d ON od.id_dish = d.id_dish
                WHERE o.status = 'активен'
                ORDER BY o.order_date
            """)

            orders_data = cursor.fetchall()
            cursor.close()

            self.orders_table.setRowCount(len(orders_data))
            for row_idx, row_data in enumerate(orders_data):
                for col_idx, col_data in enumerate(row_data):
                    self.orders_table.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки заказов: {e}")

    def complete_order(self):
        selected_items = self.orders_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Внимание", "Выберите заказ для завершения")
            return

        row = selected_items[0].row()
        order_id = self.orders_table.item(row, 0).text()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE orders SET status = 'выполнен' WHERE id_order = %s
            """, (order_id,))
            conn.commit()
            cursor.close()

            QMessageBox.information(self, "Успех", "Заказ завершен!")
            self.load_orders()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка завершения заказа: {e}")


class WaiterPanel(QWidget):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel(f"Панель официанта - {self.user_data['name']}")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        layout.addWidget(title)

        tabs_layout = QHBoxLayout()

        # Левая часть - заказы
        orders_widget = QWidget()
        orders_layout = QVBoxLayout()
        orders_widget.setLayout(orders_layout)

        orders_title = QLabel("Активные заказы")
        orders_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        orders_layout.addWidget(orders_title)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels([
            "ID заказа", "Дата", "Гость", "Стол", "Сумма"
        ])
        orders_layout.addWidget(self.orders_table)

        # Правая часть - бронирования
        reservations_widget = QWidget()
        reservations_layout = QVBoxLayout()
        reservations_widget.setLayout(reservations_layout)

        reservations_title = QLabel("Забронированные столы")
        reservations_title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        reservations_layout.addWidget(reservations_title)

        self.reservations_table = QTableWidget()
        self.reservations_table.setColumnCount(5)
        self.reservations_table.setHorizontalHeaderLabels([
            "ID брони", "Стол", "Гость", "Дата", "Время"
        ])
        reservations_layout.addWidget(self.reservations_table)

        tabs_layout.addWidget(orders_widget)
        tabs_layout.addWidget(reservations_widget)
        layout.addLayout(tabs_layout)

        self.refresh_btn = QPushButton("Обновить данные")
        self.refresh_btn.clicked.connect(self.load_data)
        layout.addWidget(self.refresh_btn)

        self.setLayout(layout)

    def load_data(self):
        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT o.id_order, o.order_date, g.name, 
                       t.table_number, o.total_amount
                FROM orders o
                JOIN guests g ON o.id_guest = g.id_guest
                LEFT JOIN reservations r ON o.id_reservation = r.id_reservation
                LEFT JOIN tables t ON r.id_table = t.id_table
                WHERE o.status = 'активен'
                ORDER BY o.order_date
            """)
            orders_data = cursor.fetchall()

            cursor.execute("""
                SELECT r.id_reservation, t.table_number, g.name, 
                       r.reservation_date, r.reservation_time_start
                FROM reservations r
                JOIN tables t ON r.id_table = t.id_table
                JOIN guests g ON r.id_guest = g.id_guest
                WHERE r.status IN ('active', 'confirmed')
                ORDER BY r.reservation_date, r.reservation_time_start
            """)
            reservations_data = cursor.fetchall()

            cursor.close()

            self.orders_table.setRowCount(len(orders_data))
            for row_idx, row_data in enumerate(orders_data):
                for col_idx, col_data in enumerate(row_data):
                    self.orders_table.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))

            self.reservations_table.setRowCount(len(reservations_data))
            for row_idx, row_data in enumerate(reservations_data):
                for col_idx, col_data in enumerate(row_data):
                    self.reservations_table.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных: {e}")


class EmployeeMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.user_data = None
        self.init_ui()
        self.show_login()

    def init_ui(self):
        self.setWindowTitle("Панель сотрудника ресторана")
        self.setGeometry(100, 100, 1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        self.stacked_widget = QStackedWidget()

        welcome_label = QLabel("Добро пожаловать! Пожалуйста, авторизуйтесь.")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setFont(QFont("Arial", 14))
        self.stacked_widget.addWidget(welcome_label)

        layout.addWidget(self.stacked_widget)

    def show_login(self):
        login_dialog = LoginDialog(self)
        if login_dialog.exec() == QDialog.DialogCode.Accepted:
            self.user_data = login_dialog.user_data
            self.setup_user_panel()

    def setup_user_panel(self):
        for i in reversed(range(self.stacked_widget.count())):
            widget_to_remove = self.stacked_widget.widget(i)
            self.stacked_widget.removeWidget(widget_to_remove)

        if self.user_data['post'] == 'повар':
            self.cook_panel = CookPanel(self.user_data)
            self.stacked_widget.addWidget(self.cook_panel)
            self.setWindowTitle(f"Панель повара - {self.user_data['name']}")

        elif self.user_data['post'] == 'официант':
            self.waiter_panel = WaiterPanel(self.user_data)
            self.stacked_widget.addWidget(self.waiter_panel)
            self.setWindowTitle(f"Панель официанта - {self.user_data['name']}")

        else:
            QMessageBox.critical(self, "Ошибка", "Неизвестная роль пользователя")
            self.show_login()

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, 'Выход',
            'Вы уверены, что хотите выйти?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            event.accept()
        else:
            event.ignore()


def main():
    app = QApplication(sys.argv)

    app.setStyleSheet("""
        QMainWindow {
            background-color: #ecf0f1;
        }
        QTableWidget {
            background-color: white;
            border: 1px solid #bdc3c7;
            border-radius: 5px;
        }
        QHeaderView::section {
            background-color: #34495e;
            color: white;
            padding: 5px;
            border: none;
        }
    """)

    window = EmployeeMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()