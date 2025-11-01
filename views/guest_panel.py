import sys
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QDialog, QComboBox, QSpinBox, QFormLayout,
                             QGroupBox, QTabWidget, QScrollArea, QGridLayout)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from database.database import conn
from datetime import datetime, date


class GuestPanel(QMainWindow):
    def __init__(self, guest_id, name):
        super().__init__()
        self.showMaximized()
        self.guest_id = guest_id
        self.name = name
        self.cart = []
        self.init_ui()


    def init_ui(self):
        self.setWindowTitle(f"Панель гостя: {self.name}")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Приветствие
        welcome_label = QLabel(f"Добро пожаловать, {self.name}!")
        welcome_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(welcome_label)


        self.tabs = QTabWidget()

        # Вкладка меню
        self.menu_tab = QWidget()
        self.setup_menu_tab()
        self.tabs.addTab(self.menu_tab, "🍽️ Меню")

        # Вкладка корзины и заказа
        self.order_tab = QWidget()
        self.setup_order_tab()
        self.tabs.addTab(self.order_tab, "🛒 Корзина")

        # Вкладка моих заказов
        self.orders_tab = QWidget()
        self.setup_orders_tab()
        self.tabs.addTab(self.orders_tab, "📋 Мои заказы")

        # Вкладка бронирования столов
        self.booking_tab = QWidget()
        self.setup_booking_tab()
        self.tabs.addTab(self.booking_tab, "📅 Бронирование")

        # Вкладка профиля
        self.profile_tab = QWidget()
        self.setup_profile_tab()
        self.tabs.addTab(self.profile_tab, "👤 Профиль")

        layout.addWidget(self.tabs)

    def setup_menu_tab(self):
        """Настройка вкладки меню с блюдами"""
        layout = QVBoxLayout()
        self.menu_tab.setLayout(layout)

        # Фильтр по категориям
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Категория:"))

        self.category_combo = QComboBox()
        self.category_combo.addItem("Все категории")
        self.load_categories()
        self.category_combo.currentTextChanged.connect(self.load_dishes)
        filter_layout.addWidget(self.category_combo)

        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        # Область прокрутки для карточек блюд
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        self.dishes_layout = QGridLayout()
        scroll_widget.setLayout(self.dishes_layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        layout.addWidget(scroll_area)

        # Загружаем блюда
        self.load_dishes()

    def setup_order_tab(self):
        """Настройка вкладки корзины и заказа"""
        layout = QVBoxLayout()
        self.order_tab.setLayout(layout)

        # Корзина
        cart_label = QLabel("🛒 Ваша корзина:")
        cart_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(cart_label)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["Блюдо", "Цена", "Кол-во", "Сумма"])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.cart_table)

        # Итоговая сумма
        self.total_label = QLabel("Итого: 0.00 ₽")
        self.total_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(self.total_label)

        # Форма оформления заказа
        order_group = QGroupBox("Оформление заказа")
        order_layout = QFormLayout()
        order_group.setLayout(order_layout)

        # Выбор стола
        table_layout = QHBoxLayout()
        self.table_id_input = QSpinBox()
        self.table_id_input.setMinimum(1)
        self.table_id_input.setMaximum(100)
        table_layout.addWidget(QLabel("ID стола:"))
        table_layout.addWidget(self.table_id_input)

        refresh_tables_btn = QPushButton("Обновить столы")
        refresh_tables_btn.clicked.connect(self.load_available_tables_for_order)
        table_layout.addWidget(refresh_tables_btn)

        order_layout.addRow(table_layout)

        # Список доступных столов
        self.available_tables_label = QLabel("")
        order_layout.addRow("Доступные столы:", self.available_tables_label)

        # Кнопки управления корзиной
        buttons_layout = QHBoxLayout()

        clear_cart_btn = QPushButton("Очистить корзину")
        clear_cart_btn.clicked.connect(self.clear_cart)
        buttons_layout.addWidget(clear_cart_btn)

        create_order_btn = QPushButton("Оформить заказ")
        create_order_btn.clicked.connect(self.create_order_from_cart)
        create_order_btn.setStyleSheet("background-color: #4CAF50; color: white;")
        buttons_layout.addWidget(create_order_btn)

        order_layout.addRow(buttons_layout)

        layout.addWidget(order_group)

        # Загружаем доступные столы
        self.load_available_tables_for_order()

    def setup_orders_tab(self):
        """Настройка вкладки моих заказов"""
        layout = QVBoxLayout()
        self.orders_tab.setLayout(layout)

        orders_label = QLabel("📋 Мои заказы:")
        orders_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(orders_label)

        self.orders_table = QTableWidget()
        self.orders_table.setColumnCount(5)
        self.orders_table.setHorizontalHeaderLabels(["ID заказа", "ID стола", "Дата", "Статус", "Сумма"])
        self.orders_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.orders_table.doubleClicked.connect(self.show_order_details)
        layout.addWidget(self.orders_table)

        # Кнопка обновления заказов
        refresh_btn = QPushButton("Обновить заказы")
        refresh_btn.clicked.connect(self.load_my_orders)
        layout.addWidget(refresh_btn)

        # Загружаем заказы
        self.load_my_orders()

    def setup_booking_tab(self):
        """Настройка вкладки бронирования столов"""
        layout = QVBoxLayout()
        self.booking_tab.setLayout(layout)

        # Форма бронирования стола
        booking_group = QGroupBox("Забронировать стол")
        booking_layout = QFormLayout()
        booking_group.setLayout(booking_layout)

        self.booking_table_id = QSpinBox()
        self.booking_table_id.setMinimum(1)
        self.booking_table_id.setMaximum(100)
        booking_layout.addRow("ID стола:", self.booking_table_id)

        self.booking_date_input = QLineEdit()
        self.booking_date_input.setPlaceholderText("ГГГГ-ММ-ДД")
        self.booking_date_input.setText(date.today().isoformat())
        booking_layout.addRow("Дата:", self.booking_date_input)

        self.booking_time_input = QLineEdit()
        self.booking_time_input.setPlaceholderText("ЧЧ:ММ")
        self.booking_time_input.setText("19:00")
        booking_layout.addRow("Время:", self.booking_time_input)

        book_table_btn = QPushButton("Забронировать стол")
        book_table_btn.clicked.connect(self.book_table)
        booking_layout.addRow(book_table_btn)

        layout.addWidget(booking_group)

    def setup_profile_tab(self):
        """Настройка вкладки профиля"""
        layout = QVBoxLayout()
        self.profile_tab.setLayout(layout)

        # Получаем данные пользователя
        cursor = conn.cursor()
        cursor.execute("""
            SELECT name, phone_num, email 
            FROM guests WHERE id_guest = %s
        """, (self.guest_id,))

        guest_data = cursor.fetchone()
        cursor.close()

        if guest_data:
            name, phone_num, email = guest_data

            profile_group = QGroupBox("Мой профиль")
            profile_layout = QVBoxLayout()
            profile_group.setLayout(profile_layout)

            profile_layout.addWidget(QLabel(f"👤 Имя: {name}"))
            profile_layout.addWidget(QLabel(f"📱 Телефон: {phone_num}"))
            profile_layout.addWidget(QLabel(f"📧 Email: {email}"))

            profile_group.setLayout(profile_layout)
            layout.addWidget(profile_group)

        # Кнопка выхода
        logout_btn = QPushButton("🚪 Выйти из аккаунта")
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)

        layout.addStretch()

    def load_categories(self):
        """Загрузка категорий из БД"""
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM categories")
            categories = cursor.fetchall()
            cursor.close()

            for category in categories:
                self.category_combo.addItem(category[0])

        except Exception as e:
            print(f"Ошибка загрузки категорий: {e}")

    def load_dishes(self):
        """Загрузка блюд из БД"""
        try:
            cursor = conn.cursor()
            category = self.category_combo.currentText()

            if category == "Все категории":
                cursor.execute("""
                    SELECT d.id_dish, d.name, d.description, d.price, c.name as category_name 
                    FROM dishes d 
                    JOIN categories c ON d.id_category = c.id_category
                """)
            else:
                cursor.execute("""
                    SELECT d.id_dish, d.name, d.description, d.price, c.name as category_name 
                    FROM dishes d 
                    JOIN categories c ON d.id_category = c.id_category
                    WHERE c.name = %s
                """, (category,))

            dishes = cursor.fetchall()
            cursor.close()

            # Очищаем layout
            for i in reversed(range(self.dishes_layout.count())):
                widget = self.dishes_layout.itemAt(i).widget()
                if widget:
                    widget.setParent(None)

            # Добавляем карточки блюд
            for i, dish in enumerate(dishes):
                card = self.create_dish_card(dish)
                self.dishes_layout.addWidget(card, i // 3, i % 3)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки меню: {e}")

    def create_dish_card(self, dish):
        """Создание карточки блюда"""
        card = QGroupBox()
        card_layout = QVBoxLayout()
        card.setLayout(card_layout)

        # Название и цена
        name_label = QLabel(dish[1])
        name_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        card_layout.addWidget(name_label)

        price_label = QLabel(f"{dish[3]} ₽")
        price_label.setFont(QFont("Arial", 11))
        card_layout.addWidget(price_label)

        # Описание
        if dish[2]:
            desc_label = QLabel(dish[2])
            desc_label.setWordWrap(True)
            desc_label.setStyleSheet("color: #666;")
            card_layout.addWidget(desc_label)

        # Категория
        category_label = QLabel(f"Категория: {dish[4]}")
        category_label.setStyleSheet("color: #888; font-size: 10px;")
        card_layout.addWidget(category_label)

        # Кнопка добавления в корзину
        add_btn = QPushButton("Добавить в корзину")
        add_btn.clicked.connect(lambda: self.add_to_cart(dish))
        card_layout.addWidget(add_btn)

        return card

    def add_to_cart(self, dish):
        """Добавление блюда в корзину"""
        dish_id, name, description, price, category_name = dish

        # Проверяем, есть ли уже это блюдо в корзине
        for item in self.cart:
            if item['id'] == dish_id:
                item['quantity'] += 1
                self.update_cart_display()
                return

        # Добавляем новое блюдо
        self.cart.append({
            'id': dish_id,
            'name': name,
            'price': float(price),
            'quantity': 1
        })

        self.update_cart_display()
        QMessageBox.information(self, "Успех", f"{name} добавлен в корзину!")

    def update_cart_display(self):
        """Обновление отображения корзины"""
        self.cart_table.setRowCount(len(self.cart))
        total = 0

        for row, item in enumerate(self.cart):
            self.cart_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.cart_table.setItem(row, 1, QTableWidgetItem(f"{item['price']:.2f} ₽"))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))

            item_total = item['price'] * item['quantity']
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"{item_total:.2f} ₽"))
            total += item_total

        self.total_label.setText(f"Итого: {total:.2f} ₽")

    def clear_cart(self):
        """Очистка корзины"""
        self.cart.clear()
        self.update_cart_display()

    def load_available_tables_for_order(self):
        """Загрузка доступных столов для заказа"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_table, seats 
                FROM tables 
                WHERE status = 'свободен'
            """)
            tables = cursor.fetchall()
            cursor.close()

            tables_text = ", ".join([f"№{table[0]} ({table[1]} мест)" for table in tables])
            self.available_tables_label.setText(tables_text or "Нет доступных столов")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки столов: {e}")

    def create_order_from_cart(self):
        """Создание заказа из корзины"""
        if not self.cart:
            QMessageBox.warning(self, "Ошибка", "Корзина пуста!")
            return

        table_id = self.table_id_input.value()
        if not table_id:
            QMessageBox.warning(self, "Ошибка", "Выберите стол!")
            return

        try:
            cursor = conn.cursor()

            # Проверяем доступность стола
            cursor.execute("SELECT status FROM tables WHERE id_table = %s", (table_id,))
            table_status = cursor.fetchone()

            if not table_status:
                QMessageBox.warning(self, "Ошибка", "Стол не найден")
                return

            if table_status[0] != 'свободен':
                QMessageBox.warning(self, "Ошибка", "Стол уже занят или забронирован")
                return

            # Получаем ID сотрудника (можно использовать любого сотрудника или NULL если разрешено)
            cursor.execute("SELECT id_staff FROM staff LIMIT 1")
            staff_result = cursor.fetchone()
            staff_id = staff_result[0] if staff_result else 1

            # Рассчитываем общую сумму
            total_amount = sum(item['price'] * item['quantity'] for item in self.cart)

            # Создаем заказ
            cursor.execute("""
                INSERT INTO orders (id_staff, id_guest, id_table, total_amount, status)
                VALUES (%s, %s, %s, %s, 'активен')
                RETURNING id_order
            """, (staff_id, self.guest_id, table_id, total_amount))

            order_id = cursor.fetchone()[0]

            # Добавляем детали заказа
            for item in self.cart:
                cursor.execute("""
                    INSERT INTO order_details (id_order, id_dish, quantity, price)
                    VALUES (%s, %s, %s, %s)
                """, (order_id, item['id'], item['quantity'], item['price']))

            # Обновляем статус стола
            cursor.execute("""
                UPDATE tables SET status = 'занят' 
                WHERE id_table = %s
            """, (table_id,))

            conn.commit()
            cursor.close()

            QMessageBox.information(self, "Успех", f"Заказ #{order_id} создан успешно!\nСумма: {total_amount:.2f} ₽")
            self.clear_cart()
            self.load_available_tables_for_order()
            self.load_my_orders()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Ошибка", f"Ошибка создания заказа: {e}")

    def load_my_orders(self):
        """Загрузка заказов текущего гостя"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_order, id_table, order_date, status, total_amount
                FROM orders 
                WHERE id_guest = %s
                ORDER BY order_date DESC
            """, (self.guest_id,))
            orders = cursor.fetchall()
            cursor.close()

            self.orders_table.setRowCount(len(orders))
            for row, order in enumerate(orders):
                id_order, id_table, order_date, status, total_amount = order
                self.orders_table.setItem(row, 0, QTableWidgetItem(str(id_order)))
                self.orders_table.setItem(row, 1, QTableWidgetItem(str(id_table)))
                self.orders_table.setItem(row, 2, QTableWidgetItem(str(order_date)))
                self.orders_table.setItem(row, 3, QTableWidgetItem(status))
                self.orders_table.setItem(row, 4, QTableWidgetItem(f"{total_amount:.2f} ₽"))

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки заказов: {e}")

    def show_order_details(self, index):
        """Показать детали заказа"""
        order_id = self.orders_table.item(index.row(), 0).text()
        self.show_order_details_dialog(order_id)

    def show_order_details_dialog(self, order_id):
        """Диалог с деталями заказа"""
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT d.name, od.quantity, od.price, (od.quantity * od.price) as total
                FROM order_details od
                JOIN dishes d ON od.id_dish = d.id_dish
                WHERE od.id_order = %s
            """, (order_id,))
            details = cursor.fetchall()
            cursor.close()

            dialog = QDialog(self)
            dialog.setWindowTitle(f"Детали заказа #{order_id}")
            dialog.setFixedSize(500, 400)

            layout = QVBoxLayout()

            table = QTableWidget()
            table.setColumnCount(4)
            table.setHorizontalHeaderLabels(["Блюдо", "Кол-во", "Цена", "Сумма"])
            table.setRowCount(len(details))
            table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

            total = 0
            for row, detail in enumerate(details):
                name, quantity, price, item_total = detail
                table.setItem(row, 0, QTableWidgetItem(name))
                table.setItem(row, 1, QTableWidgetItem(str(quantity)))
                table.setItem(row, 2, QTableWidgetItem(f"{price:.2f} ₽"))
                table.setItem(row, 3, QTableWidgetItem(f"{item_total:.2f} ₽"))
                total += item_total

            layout.addWidget(table)
            layout.addWidget(QLabel(f"Общая сумма: {total:.2f} ₽"))

            dialog.setLayout(layout)
            dialog.exec()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка загрузки деталей заказа: {e}")

    def book_table(self):
        """Бронирование стола через создание заказа"""
        table_id = self.booking_table_id.value()
        booking_date = self.booking_date_input.text().strip()
        booking_time = self.booking_time_input.text().strip()

        if not booking_date or not booking_time:
            QMessageBox.warning(self, "Ошибка", "Заполните дату и время")
            return

        try:
            cursor = conn.cursor()

            # Проверяем доступность стола
            cursor.execute("SELECT status FROM tables WHERE id_table = %s", (table_id,))
            table_status = cursor.fetchone()

            if not table_status:
                QMessageBox.warning(self, "Ошибка", "Стол не найден")
                return

            if table_status[0] != 'свободен':
                QMessageBox.warning(self, "Ошибка", "Стол уже занят или забронирован")
                return

            # Получаем ID сотрудника
            cursor.execute("SELECT id_staff FROM staff LIMIT 1")
            staff_result = cursor.fetchone()
            staff_id = staff_result[0] if staff_result else 1

            # Создаем заказ-бронирование
            cursor.execute("""
                INSERT INTO orders (id_staff, id_guest, id_table, total_amount, status)
                VALUES (%s, %s, %s, 0, 'активен')
            """, (staff_id, self.guest_id, table_id))

            # Обновляем статус стола
            cursor.execute("""
                UPDATE tables SET status = 'забронирован' 
                WHERE id_table = %s
            """, (table_id,))

            conn.commit()
            cursor.close()

            QMessageBox.information(self, "Успех", "Стол забронирован успешно!")
            self.load_my_orders()

        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Ошибка", f"Ошибка бронирования: {e}")

    def logout(self):
        """Выход из аккаунта"""
        self.close()
        from auth_registr.guest_login import GuestLoginWindow
        login_window = GuestLoginWindow()
        login_window.show()