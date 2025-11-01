import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, QTableWidget,
    QTableWidgetItem, QDialog, QStackedWidget,QGraphicsOpacityEffect
)
from database.database import conn

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, pyqtProperty, QPointF, QEasingCurve
from PyQt6.QtGui import QFont, QPainter, QPen, QColor,QPainterPath


class ManimWelcomeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        QTimer.singleShot(100, self.show_animation)

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        self.setLayout(layout)

        self.setStyleSheet("background-color: #1e1e1e ;")

        # первая строка
        self.welcome_letters = self.create_text_line("Добро пожаловать", 36, "#3498db")
        # вторая строка
        self.admin_letters = self.create_text_line("в панель администратора", 28, "#3498db")
        # подзаголовок
        self.subtitle_letters = self.create_text_line("Выберите раздел для управления в левом меню", 18, "#7f8c8d")

        layout.addStretch()
        layout.addWidget(self.make_widget_from_letters(self.welcome_letters))
        layout.addWidget(self.make_widget_from_letters(self.admin_letters))
        layout.addWidget(self.make_widget_from_letters(self.subtitle_letters))
        layout.addStretch()

    def create_text_line(self, text, font_size, color):
        """Создает список QLabel для строки текста"""
        letters = []
        for char in text:
            label = QLabel(char)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFont(QFont("Courier New", font_size, QFont.Weight.Bold))
            label.setStyleSheet(f"color: {color}; background: transparent;")

            # Добавляем эффект прозрачности
            opacity_effect = QGraphicsOpacityEffect()
            opacity_effect.setOpacity(0)
            label.setGraphicsEffect(opacity_effect)
            label.opacity_effect = opacity_effect

            letters.append(label)
        return letters

    def make_widget_from_letters(self, letters):
        """Создает горизонтальный контейнер из списка букв"""
        layout = QHBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(0)
        widget = QWidget()
        widget.setLayout(layout)
        for l in letters:
            layout.addWidget(l)
        return widget

    def show_animation(self):
        """Анимация появления текста"""
        # Первая строка
        self.animate_typing_sequence(self.welcome_letters, 70)
        # Вторая строка — чуть позже
        total_1 = len(self.welcome_letters) * 70 + 500
        QTimer.singleShot(total_1, lambda: self.animate_typing_sequence(self.admin_letters, 60))
        # Подзаголовок — ещё позже
        total_2 = total_1 + len(self.admin_letters) * 60 + 500
        QTimer.singleShot(total_2, lambda: self.animate_typing_sequence(self.subtitle_letters, 40))

    def animate_typing_sequence(self, letters, letter_delay):
        """Постепенное появление каждой буквы"""
        for i, label in enumerate(letters):
            QTimer.singleShot(i * letter_delay, lambda lbl=label: self.fade_in_letter(lbl))

    def fade_in_letter(self, label):
        """Плавное появление одной буквы"""
        anim = QPropertyAnimation(label.opacity_effect, b"opacity")
        anim.setDuration(300)
        anim.setStartValue(0)
        anim.setEndValue(1)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        # сохраняем ссылку, иначе анимация может быть уничтожена GC
        label.animation = anim

class AddStaffDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Новый сотрудник")
        self.showMaximized()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Поля ввода
        fields = [
            ("Имя:", QLineEdit()),
            ("Должность:", QLineEdit()),
            ("Логин:", QLineEdit()),
            ("Пароль:", QLineEdit())
        ]

        self.name_input, self.post_input, self.login_input, self.password_input = [field[1] for field in fields]
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        for label_text, input_widget in fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(label_text))
            field_layout.addWidget(input_widget)
            layout.addLayout(field_layout)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_staff)
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def save_staff(self):
        if not all([self.name_input.text(), self.post_input.text(),
                    self.login_input.text(), self.password_input.text()]):
            QMessageBox.warning(self, "Ошибка", "Все поля должны быть заполнены")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO staff (name, post, login, password) 
                VALUES (%s, %s, %s, %s)
            """, (
                self.name_input.text().strip(),
                self.post_input.text().strip(),
                self.login_input.text().strip(),
                self.password_input.text().strip()
            ))
            conn.commit()
            cursor.close()
            QMessageBox.information(self, "Успех", "Сотрудник добавлен")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка добавления: {e}")


class EditStaffDialog(QDialog):
    def __init__(self, parent=None, staff_data=None):
        super().__init__(parent)
        self.staff_data = staff_data
        self.setWindowTitle("Редактирование сотрудника")
        self.showMaximized()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Поля ввода с текущими данными
        self.name_input = QLineEdit(self.staff_data[1])
        self.post_input = QLineEdit(self.staff_data[2])
        self.login_input = QLineEdit(self.staff_data[3])
        self.password_input = QLineEdit(self.staff_data[4])
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)

        fields = [
            ("Имя:", self.name_input),
            ("Должность:", self.post_input),
            ("Логин:", self.login_input),
            ("Пароль:", self.password_input)
        ]

        for label_text, input_widget in fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(label_text))
            field_layout.addWidget(input_widget)
            layout.addLayout(field_layout)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.update_btn = QPushButton("Обновить")
        self.update_btn.clicked.connect(self.update_staff)
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def update_staff(self):
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE staff 
                SET name=%s, post=%s, login=%s, password=%s 
                WHERE id_staff=%s
            """, (
                self.name_input.text().strip(),
                self.post_input.text().strip(),
                self.login_input.text().strip(),
                self.password_input.text().strip(),
                self.staff_data[0]
            ))
            conn.commit()
            cursor.close()
            QMessageBox.information(self, "Успех", "Данные сотрудника обновлены")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка обновления: {e}")


class DeleteStaffDialog(QDialog):
    def __init__(self, parent=None, staff_data=None):
        super().__init__(parent)
        self.staff_data = staff_data
        self.setWindowTitle("Удаление сотрудника")
        self.showMaximized()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        layout.addWidget(QLabel(f"Вы уверены, что хотите удалить сотрудника:"))
        layout.addWidget(QLabel(f"Имя: {self.staff_data[1]}"))
        layout.addWidget(QLabel(f"Должность: {self.staff_data[2]}"))

        # Кнопки
        btn_layout = QHBoxLayout()
        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self.delete_staff)
        self.delete_btn.setStyleSheet("background-color: #ffcccc;")
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def delete_staff(self):
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM staff WHERE id_staff=%s", (self.staff_data[0],))
            conn.commit()
            cursor.close()
            QMessageBox.information(self, "Успех", "Сотрудник удален")
            self.accept()
        except Exception as e:
            if "foreign key" in str(e).lower():
                QMessageBox.critical(self, "Ошибка",
                                     "Нельзя удалить сотрудника, так как он связан с заказами.")
            else:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления: {e}")


class AdminPanel(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
        # НЕ загружаем данные сотрудников сразу!

    def init_ui(self):
        self.setWindowTitle("Админ панель - Управление сотрудниками")
        self.showMaximized()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Сетка для кнопок и контента
        grid_layout = QHBoxLayout()

        # Левая панель с кнопками
        left_panel = QWidget()
        left_panel.setFixedWidth(200)
        left_layout = QVBoxLayout()
        left_panel.setLayout(left_layout)

        # Кнопки управления
        self.new_record_btn = QPushButton("Новая запись")
        self.new_record_btn.clicked.connect(self.new_record)
        self.new_record_btn.setFixedHeight(40)

        self.update_data_btn = QPushButton("Изменить данные")
        self.update_data_btn.clicked.connect(self.update_data)
        self.update_data_btn.setFixedHeight(40)

        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self.delete_record)
        self.delete_btn.setFixedHeight(40)

        self.refresh_btn = QPushButton("Обновить")
        self.refresh_btn.clicked.connect(self.refresh_data)
        self.refresh_btn.setFixedHeight(40)

        self.warehouse_btn = QPushButton("Управление складом")
        self.warehouse_btn.clicked.connect(self.open_warehouse)
        self.warehouse_btn.setFixedHeight(40)

        # Кнопки экспорта
        self.export_excel_btn = QPushButton("excel экспорт")
        self.export_excel_btn.clicked.connect(self.export_excel)
        self.export_excel_btn.setFixedHeight(30)

        self.export_txt_btn = QPushButton("txt экспорт")
        self.export_txt_btn.clicked.connect(self.export_txt)
        self.export_txt_btn.setFixedHeight(30)

        # Добавляем кнопки в левую панель
        left_layout.addWidget(self.new_record_btn)
        left_layout.addWidget(self.update_data_btn)
        left_layout.addWidget(self.delete_btn)
        left_layout.addWidget(self.refresh_btn)
        left_layout.addWidget(self.warehouse_btn)
        left_layout.addStretch()
        left_layout.addWidget(self.export_excel_btn)
        left_layout.addWidget(self.export_txt_btn)

        # Правая панель с контентом (StackedWidget)
        self.stacked_widget = QStackedWidget()

        # 1. Приветственный экран
        self.welcome_widget =  ManimWelcomeWidget()
        self.stacked_widget.addWidget(self.welcome_widget)

        # 2. Управление сотрудниками (создаем, но не показываем сразу)
        self.staff_widget = QWidget()
        self.init_staff_widget()
        self.stacked_widget.addWidget(self.staff_widget)

        # Добавляем панели в основную сетку
        grid_layout.addWidget(left_panel)
        grid_layout.addWidget(self.stacked_widget)

        layout.addLayout(grid_layout)

        # Показываем приветственный экран по умолчанию
        self.stacked_widget.setCurrentIndex(0)

    def init_staff_widget(self):
        """Инициализация виджета управления сотрудниками"""
        layout = QVBoxLayout()
        self.staff_widget.setLayout(layout)

        # Таблица сотрудников
        self.staff_table = QTableWidget()
        self.staff_table.setColumnCount(5)
        self.staff_table.setHorizontalHeaderLabels(["ID", "Имя", "Должность", "Логин", "Пароль"])

        # Настройка ширины колонок
        self.staff_table.setColumnWidth(0, 50)  # ID
        self.staff_table.setColumnWidth(1, 100)  # Имя
        self.staff_table.setColumnWidth(2, 120)  # Должность
        self.staff_table.setColumnWidth(3, 100)  # Логин
        self.staff_table.setColumnWidth(4, 115)  # Пароль

        layout.addWidget(self.staff_table)

    def load_staff_data(self):
        """Загрузка данных сотрудников из базы данных"""
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT id_staff, name, post, login, password FROM staff ORDER BY id_staff")
            staff_data = cursor.fetchall()
            cursor.close()

            self.staff_table.setRowCount(len(staff_data))
            for row_idx, row_data in enumerate(staff_data):
                for col_idx, col_data in enumerate(row_data):
                    self.staff_table.setItem(row_idx, col_idx, QTableWidgetItem(str(col_data)))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки данных: {e}")

    def new_record(self):
        """Новая запись - добавление сотрудника"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_staff_management()

        dialog = AddStaffDialog(self)
        if dialog.exec():
            self.load_staff_data()

    def update_data(self):
        """Изменение данных сотрудника"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_staff_management()
            return

        selected_items = self.staff_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Внимание", "Выберите сотрудника для редактирования")
            return

        row = selected_items[0].row()
        staff_data = [
            self.staff_table.item(row, 0).text(),  # ID
            self.staff_table.item(row, 1).text(),  # Имя
            self.staff_table.item(row, 2).text(),  # Должность
            self.staff_table.item(row, 3).text(),  # Логин
            self.staff_table.item(row, 4).text()  # Пароль
        ]

        dialog = EditStaffDialog(self, staff_data)
        if dialog.exec():
            self.load_staff_data()

    def delete_record(self):
        """Удаление сотрудника"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_staff_management()
            return

        selected_items = self.staff_table.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Внимание", "Выберите сотрудника для удаления")
            return

        row = selected_items[0].row()
        staff_data = [
            self.staff_table.item(row, 0).text(),  # ID
            self.staff_table.item(row, 1).text(),  # Имя
            self.staff_table.item(row, 2).text(),  # Должность
            self.staff_table.item(row, 3).text(),  # Логин
            self.staff_table.item(row, 4).text()  # Пароль
        ]

        dialog = DeleteStaffDialog(self, staff_data)
        if dialog.exec():
            self.load_staff_data()

    def show_staff_management(self):
        """Показывает раздел управления сотрудниками"""
        self.stacked_widget.setCurrentIndex(1)  # Переключаем на сотрудников
        self.load_staff_data()  # Загружаем данные

    def open_warehouse(self):
        from windows.warehouse_window import WarehouseWindow
        self.warehouse_window = WarehouseWindow(self)
        self.warehouse_window.exec()

    def refresh_data(self):
        """Обновление данных"""
        if self.stacked_widget.currentIndex() == 1:  # Если открыты сотрудники
            self.load_staff_data()
        QMessageBox.information(self, "Обновление", "Данные обновлены")

    def export_excel(self):
        """Экспорт в Excel"""
        try:
            # Здесь будет код для экспорта в Excel
            QMessageBox.information(self, "Экспорт", "Функция экспорта в Excel будет реализована позже")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {e}")

    def export_txt(self):
        """Экспорт в TXT"""
        try:
            QMessageBox.information(self, "Экспорт", "Функция экспорта в TXT будет реализована позже")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка экспорта: {e}")


def main():
    app = QApplication(sys.argv)
    window = AdminPanel()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()