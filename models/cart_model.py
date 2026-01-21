from PySide6.QtCore import Qt, QAbstractListModel, QModelIndex, Slot, Signal, QDateTime
from PySide6.QtSql import QSqlQuery, QSqlDatabase


class CartModel(QAbstractListModel):
    cartUpdated = Signal()

    ID_ROLE = Qt.UserRole + 1
    ITEM_TYPE_ROLE = Qt.UserRole + 2
    ITEM_ID_ROLE = Qt.UserRole + 3
    TITLE_ROLE = Qt.UserRole + 4
    PRICE_ROLE = Qt.UserRole + 5
    QUANTITY_ROLE = Qt.UserRole + 6

    checkoutSuccess = Signal()

    def __init__(self, books_model, stationery_model):
        super().__init__()
        self._cart = []
        self.books_model = books_model
        self.stationery_model = stationery_model
        self.load_cart()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.ITEM_TYPE_ROLE: b"item_type",
            self.ITEM_ID_ROLE: b"item_id",
            self.TITLE_ROLE: b"title",
            self.PRICE_ROLE: b"price",
            self.QUANTITY_ROLE: b"quantity",
        }

    def rowCount(self, parent=QModelIndex()):
        return len(self._cart)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        item = self._cart[index.row()]
        if role == self.ID_ROLE:
            return item["id"]
        if role == self.ITEM_TYPE_ROLE:
            return item["item_type"]
        if role == self.ITEM_ID_ROLE:
            return item["item_id"]
        if role == self.TITLE_ROLE:
            return item["title"]
        if role == self.PRICE_ROLE:
            return item["price"]
        if role == self.QUANTITY_ROLE:
            return item["quantity"]
        return None

    @Slot()
    def load_cart(self):
        query = QSqlQuery()
        query.exec("SELECT id, item_type, item_id, title, price, quantity FROM cart")
        self.beginResetModel()
        self._cart = []
        while query.next():
            self._cart.append({
                "id": query.value(0),
                "item_type": query.value(1),
                "item_id": query.value(2),
                "title": query.value(3),
                "price": query.value(4),
                "quantity": query.value(5),
            })
        self.endResetModel()
        self.cartUpdated.emit()

    @Slot(str, int, str, float, int)
    def addToCart(self, item_type, item_id, title, price, quantity):
        if item_type == "book":
            available = next((b["quantity"] for b in self.books_model._books if b["id"] == item_id), 0)
        else:
            available = next((s["quantity"] for s in self.stationery_model._items if s["id"] == item_id), 0)
        if available < quantity:
            return

        existing_item = next((x for x in self._cart if x["item_type"] == item_type and x["item_id"] == item_id), None)
        if existing_item:
            new_quantity = existing_item["quantity"] + quantity
            query = QSqlQuery()
            query.prepare("UPDATE cart SET quantity = ? WHERE id = ?")
            query.addBindValue(new_quantity)
            query.addBindValue(existing_item["id"])
            query.exec()
        else:
            query = QSqlQuery()
            query.prepare("INSERT INTO cart (item_type, item_id, title, price, quantity) VALUES (?, ?, ?, ?, ?)")
            query.addBindValue(item_type)
            query.addBindValue(item_id)
            query.addBindValue(title)
            query.addBindValue(price)
            query.addBindValue(quantity)
            query.exec()

        if item_type == "book":
            self.books_model.decrease_quantity(item_id, quantity)
        else:
            self.stationery_model.decrease_quantity(item_id, quantity)

        self.load_cart()
        self.books_model.load_books()
        self.stationery_model.load_items()

    @Slot(int)
    def removeItem(self, cart_id):
        item = next((x for x in self._cart if x["id"] == cart_id), None)
        if item:
            if item["item_type"] == "book":
                self.books_model.increase_quantity(item["item_id"], item["quantity"])
            else:
                self.stationery_model.increase_quantity(item["item_id"], item["quantity"])
            query = QSqlQuery()
            query.prepare("DELETE FROM cart WHERE id = ?")
            query.addBindValue(cart_id)
            query.exec()
            self.load_cart()
            self.books_model.load_books()
            self.stationery_model.load_items()

    @Slot()
    def clearCart(self):
        for item in self._cart:
            if item["item_type"] == "book":
                self.books_model.increase_quantity(item["item_id"], item["quantity"])
            else:
                self.stationery_model.increase_quantity(item["item_id"], item["quantity"])
        query = QSqlQuery()
        query.exec("DELETE FROM cart")
        self.load_cart()
        self.books_model.load_books()
        self.stationery_model.load_items()

    @Slot(int)
    def increaseCartQuantity(self, cart_id):
        item = next((x for x in self._cart if x["id"] == cart_id), None)
        if not item:
            return

        # 1. Проверяем наличие на складе
        if item["item_type"] == "book":
            available = next((b["quantity"] for b in self.books_model._books if b["id"] == item["item_id"]), 0)
            model_to_decrease = self.books_model
        else:
            available = next((s["quantity"] for s in self.stationery_model._items if s["id"] == item["item_id"]), 0)
            model_to_decrease = self.stationery_model

        if available < 1:
            # Нет в наличии, не можем увеличить
            return

        # 2. Увеличиваем количество в корзине (в БД)
        query = QSqlQuery()
        query.prepare("UPDATE cart SET quantity = quantity + 1 WHERE id = ?")
        query.addBindValue(cart_id)
        query.exec()

        # 3. Уменьшаем количество на складе
        model_to_decrease.decrease_quantity(item["item_id"], 1)

        # 4. Перезагружаем обе модели
        self.load_cart()
        self.books_model.load_books()
        self.stationery_model.load_items()

    @Slot(int)
    def decreaseCartQuantity(self, cart_id):
        item = next((x for x in self._cart if x["id"] == cart_id), None)
        if not item:
            return

        if item["quantity"] <= 1:
            # Если количество станет 0 или меньше, вызываем removeItem (который удаляет полностью)
            self.removeItem(cart_id)
            return

        # 1. Уменьшаем количество в корзине (в БД)
        query = QSqlQuery()
        query.prepare("UPDATE cart SET quantity = quantity - 1 WHERE id = ?")
        query.addBindValue(cart_id)
        query.exec()

        # 2. Увеличиваем количество на складе
        if item["item_type"] == "book":
            self.books_model.increase_quantity(item["item_id"], 1)
        else:
            self.stationery_model.increase_quantity(item["item_id"], 1)

        # 3. Перезагружаем обе модели
        self.load_cart()
        self.books_model.load_books()
        self.stationery_model.load_items()

    @Slot()
    def checkout(self):
        # Проверка, что корзина не пуста
        if not self._cart:
            return

        db = QSqlDatabase.database()

        # 1. Запуск транзакции
        db.transaction()

        try:
            # 2. Создание новой записи в таблице orders
            total = self.totalPrice()
            order_date = QDateTime.currentDateTime().toString(Qt.ISODate)

            query = QSqlQuery()
            query.prepare("INSERT INTO orders (order_date, total_amount) VALUES (?, ?)")
            query.addBindValue(order_date)
            query.addBindValue(total)
            if not query.exec():
                raise Exception(f"Ошибка создания заказа: {query.lastError().text()}")

            # Получение ID нового заказа
            order_id = query.lastInsertId()

            # 3. Перенос товаров из корзины в order_items
            for item in self._cart:
                query_item = QSqlQuery()
                query_item.prepare("""
                        INSERT INTO order_items (order_id, item_type, item_title, item_price, quantity) 
                        VALUES (?, ?, ?, ?, ?)
                    """)
                query_item.addBindValue(order_id)
                query_item.addBindValue(item["item_type"])
                query_item.addBindValue(item["title"])
                query_item.addBindValue(item["price"])
                query_item.addBindValue(item["quantity"])

                if not query_item.exec():
                    raise Exception(f"Ошибка добавления товара в заказ: {query_item.lastError().text()}")

            # 4. Очистка корзины
            query_clear = QSqlQuery()
            if not query_clear.exec("DELETE FROM cart"):
                raise Exception(f"Ошибка очистки корзины: {query_clear.lastError().text()}")

            # 5. Фиксация транзакции
            db.commit()

            # 6. Обновление интерфейса и отправка сигнала об успехе
            self.load_cart()
            # Обновление каталогов, если они отображаются
            self.books_model.load_books()
            self.stationery_model.load_items()

            # Отправка сигнала в QML
            self.checkoutSuccess.emit()

        except Exception as e:
            # При любой ошибке откатываем транзакцию (ничего не сохраняется)
            print(f"Checkout FAILED and rolled back: {e}")
            db.rollback()

    @Slot(result=float)
    def totalPrice(self):
        return sum(item["price"] * item["quantity"] for item in self._cart)
