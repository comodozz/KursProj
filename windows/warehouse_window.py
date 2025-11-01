from PyQt6.QtWidgets import (
    QWidget, QStackedWidget,QDialog , QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QSequentialAnimationGroup
from PyQt6.QtGui import QFont
from PyQt6.QtCore import pyqtProperty
from database.database import conn


class AnimatedWarehouseLabel(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self._opacity = 0.0
        self._scale = 0.5

    @pyqtProperty(float)
    def opacity(self):
        return self._opacity

    @opacity.setter
    def opacity(self, value):
        self._opacity = value
        self.setStyleSheet(f"""
            QLabel {{
                color: rgba(44, 62, 80, {value});
                font-size: 24px;
                font-weight: bold;
                padding: 20px;
                background-color: rgba(231, 76, 60, {value * 0.1});
                border-radius: 15px;
                margin: 30px;
                border: 2px solid rgba(231, 76, 60, {value * 0.3});
            }}
        """)

    @pyqtProperty(float)
    def scale(self):
        return self._scale

    @scale.setter
    def scale(self, value):
        self._scale = value
        font_size = int(24 * value)
        padding = int(20 * value)
        margin = int(30 * value)
        self.setStyleSheet(f"""
            QLabel {{
                color: rgba(44, 62, 80, {self._opacity});
                font-size: {font_size}px;
                font-weight: bold;
                padding: {padding}px;
                background-color: rgba(231, 76, 60, {self._opacity * 0.1});
                border-radius: 15px;
                margin: {margin}px;
                border: 2px solid rgba(231, 76, 60, {self._opacity * 0.3});
            }}
        """)


class WarehouseWelcomeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.show_welcome_animation()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Приветственная надпись для склада
        self.welcome_label = AnimatedWarehouseLabel("Добро пожаловать в управление складом")
        self.welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.welcome_label.setFont(QFont("Arial", 24, QFont.Weight.Bold))

        # Вторая строка с анимацией
        self.subtitle_label = QLabel("Система управления товарами и inventory")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setStyleSheet("""
            QLabel {
                color: rgba(127, 140, 141, 0);
                font-size: 16px;
                margin: 15px;
                font-weight: bold;
            }
        """)
        self.subtitle_label.setFont(QFont("Arial", 16))

        layout.addStretch()
        layout.addWidget(self.welcome_label)
        layout.addWidget(self.subtitle_label)
        layout.addStretch()

    def show_welcome_animation(self):
        """Плавная анимация приветствия для склада"""
        # Группа анимаций для заголовка
        title_anim_group = QParallelAnimationGroup()

        # Анимация прозрачности заголовка
        opacity_anim = QPropertyAnimation(self.welcome_label, b"opacity")
        opacity_anim.setDuration(1200)
        opacity_anim.setStartValue(0.0)
        opacity_anim.setEndValue(1.0)
        opacity_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Анимация масштаба заголовка
        scale_anim = QPropertyAnimation(self.welcome_label, b"scale")
        scale_anim.setDuration(1200)
        scale_anim.setStartValue(0.7)
        scale_anim.setEndValue(1.0)
        scale_anim.setEasingCurve(QEasingCurve.Type.OutBack)

        title_anim_group.addAnimation(opacity_anim)
        title_anim_group.addAnimation(scale_anim)

        # Анимация подзаголовка
        subtitle_anim = QPropertyAnimation(self.subtitle_label, b"styleSheet")
        subtitle_anim.setDuration(800)
        subtitle_anim.setStartValue("""
            QLabel {
                color: rgba(127, 140, 141, 0);
                font-size: 16px;
                margin: 15px;
                font-weight: bold;
            }
        """)
        subtitle_anim.setEndValue("""
            QLabel {
                color: rgba(127, 140, 141, 1);
                font-size: 16px;
                margin: 15px;
                font-weight: bold;
            }
        """)
        subtitle_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Последовательная анимация
        sequence = QSequentialAnimationGroup()
        sequence.addAnimation(title_anim_group)
        sequence.addAnimation(subtitle_anim)

        sequence.start()


class AddProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавить товар")
        self.setFixedSize(400, 350)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Поля ввода
        fields = [
            ("Название:", QLineEdit()),
            ("Количество:", QLineEdit()),
            ("Цена:", QLineEdit()),
            ("Ед.Измерения:", QLineEdit())
        ]

        self.name_input, self.quantity_input, self.price_input, self.unit_input = [field[1] for field in fields]

        # Валидация для числовых полей
        self.quantity_input.setValidator(Qt.QIntValidator(0, 1000000, self))
        self.price_input.setValidator(Qt.QDoubleValidator(0.0, 1000000.0, 2, self))

        for label_text, input_widget in fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(label_text))
            field_layout.addWidget(input_widget)
            layout.addLayout(field_layout)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_product)
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def save_product(self):
        """Сохранение нового товара"""
        if not all([self.name_input.text(), self.quantity_input.text(),
                    self.price_input.text(), self.unit_input.text()]):
            QMessageBox.warning(self, "Ошибка", "Все поля должны быть заполнены")
            return

        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO warehouse (name_item, quantity, price, unit) 
                VALUES (%s, %s, %s, %s)
            """, (
                self.name_input.text().strip(),
                int(self.quantity_input.text()),
                float(self.price_input.text()),
                self.unit_input.text().strip()
            ))
            conn.commit()
            cursor.close()
            QMessageBox.information(self, "Успех", "Товар добавлен")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка добавления: {e}")


class EditProductDialog(QDialog):
    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.product_data = product_data
        self.setWindowTitle("Редактирование товара")
        self.setFixedSize(400, 350)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Поля ввода с текущими данными
        self.name_input = QLineEdit(self.product_data[1])
        self.quantity_input = QLineEdit(str(self.product_data[2]))
        self.price_input = QLineEdit(str(self.product_data[3]))
        self.category_input = QLineEdit(self.product_data[4])

        # Валидация для числовых полей
        self.quantity_input.setValidator(Qt.QIntValidator(0, 1000000, self))
        self.price_input.setValidator(Qt.QDoubleValidator(0.0, 1000000.0, 2, self))

        fields = [
            ("Название:", self.name_input),
            ("Количество:", self.quantity_input),
            ("Цена:", self.price_input),
            ("Ед.Измерения:", self.unit_input)
        ]

        for label_text, input_widget in fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(label_text))
            field_layout.addWidget(input_widget)
            layout.addLayout(field_layout)

        # Кнопки
        btn_layout = QHBoxLayout()
        self.update_btn = QPushButton("Обновить")
        self.update_btn.clicked.connect(self.update_product)
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.update_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def update_product(self):
        """Обновление данных товара"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE warehouse 
                SET name_item=%s, quantity=%s, price=%s, unit=%s 
                WHERE id_item=%s
            """, (
                self.name_input.text().strip(),
                int(self.quantity_input.text()),
                float(self.price_input.text()),
                self.unit_input.text().strip(),
                self.product_data[0]
            ))
            conn.commit()
            cursor.close()
            QMessageBox.information(self, "Успех", "Данные товара обновлены")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка обновления: {e}")


class WarehouseWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Управление складом")
        self.setFixedSize(900, 500)
        self.init_ui()


    def init_ui(self):
        layout = QVBoxLayout()

        # Панель управления
        control_layout = QHBoxLayout()

        self.show_products_btn = QPushButton("Показать товары")
        self.show_products_btn.clicked.connect(self.show_products_management)

        self.add_btn = QPushButton("Добавить товар")
        self.add_btn.clicked.connect(self.add_product)

        self.edit_btn = QPushButton("Редактировать")
        self.edit_btn.clicked.connect(self.edit_product)

        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self.delete_product)

        self.refresh_btn = QPushButton("Обновить")
        self.refresh_btn.clicked.connect(self.load_products)

        control_layout.addWidget(self.show_products_btn)
        control_layout.addWidget(self.add_btn)
        control_layout.addWidget(self.edit_btn)
        control_layout.addWidget(self.delete_btn)
        control_layout.addWidget(self.refresh_btn)
        control_layout.addStretch()

        layout.addLayout(control_layout)

        # StackedWidget для переключения между приветствием и таблицей
        self.stacked_widget = QStackedWidget()

        # 1. Приветственный экран
        self.welcome_widget = WarehouseWelcomeWidget()
        self.stacked_widget.addWidget(self.welcome_widget)

        # 2. Управление товарами
        self.products_widget = QWidget()
        self.init_products_widget()
        self.stacked_widget.addWidget(self.products_widget)

        layout.addWidget(self.stacked_widget)
        self.setLayout(layout)

        # Показываем приветственный экран по умолчанию
        self.stacked_widget.setCurrentIndex(0)

    def init_products_widget(self):
        """Инициализация виджета управления товарами"""
        layout = QVBoxLayout()
        self.products_widget.setLayout(layout)

        # Таблица товаров
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels([
            "ID", "Название", "Количество", "Цена", "Категория"
        ])

        # Настройка таблицы
        header = self.products_table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        layout.addWidget(self.products_table)

    def show_products_management(self):
        """Показывает раздел управления товарами"""
        self.stacked_widget.setCurrentIndex(1)
        self.load_products()

    def load_products(self):
        """Загрузка данных о товарах"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_item, name_item, quantity, price, unit 
                FROM warehouse 
                ORDER BY id_item
            """)
            products = cursor.fetchall()
            cursor.close()

            self.products_table.setRowCount(len(products))
            for row_idx, row_data in enumerate(products):
                for col_idx, col_data in enumerate(row_data):
                    item = QTableWidgetItem(str(col_data))

                    # Для числовых полей выравнивание по правому краю
                    if col_idx in [0, 2, 3]:
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

                    self.products_table.setItem(row_idx, col_idx, item)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки товаров: {e}")

    def add_product(self):
        """Добавление нового товара"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_products_management()

        dialog = AddProductDialog(self)
        if dialog.exec():
            self.load_products()

    def edit_product(self):
        """Редактирование товара"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_products_management()
            return

        selected = self.products_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Внимание", "Выберите товар для редактирования")
            return

        row = selected[0].row()
        product_data = [
            self.products_table.item(row, 0).text(),  # ID
            self.products_table.item(row, 1).text(),  # Название
            self.products_table.item(row, 2).text(),  # Количество
            self.products_table.item(row, 3).text(),  # Цена
            self.products_table.item(row, 4).text()  # Категория
        ]

        dialog = EditProductDialog(self, product_data)
        if dialog.exec():
            self.load_products()

    def delete_product(self):
        """Удаление товара"""
        if self.stacked_widget.currentIndex() != 1:
            self.show_products_management()
            return

        selected = self.products_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Внимание", "Выберите товар для удаления")
            return

        product_id = self.products_table.item(selected[0].row(), 0).text()
        product_name = self.products_table.item(selected[0].row(), 1).text()

        reply = QMessageBox.question(
            self, "Подтверждение",
            f"Вы уверены, что хотите удалить товар:\n{product_name}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM products WHERE id_product = %s", (product_id,))
                conn.commit()
                cursor.close()
                QMessageBox.information(self, "Успех", "Товар удален")
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка удаления: {e}")