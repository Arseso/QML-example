from PySide6.QtCore import Qt, QAbstractListModel, QModelIndex, Slot
from PySide6.QtSql import QSqlQuery

class StationeryModel(QAbstractListModel):
    ID_ROLE = Qt.UserRole + 1
    TITLE_ROLE = Qt.UserRole + 2
    PRICE_ROLE = Qt.UserRole + 3
    QUANTITY_ROLE = Qt.UserRole + 4

    def __init__(self):
        super().__init__()
        self._items = []
        self.load_items()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.TITLE_ROLE: b"title",
            self.PRICE_ROLE: b"price",
            self.QUANTITY_ROLE: b"quantity",
        }

    def rowCount(self, parent=QModelIndex()):
        return len(self._items)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        item = self._items[index.row()]
        if role == self.ID_ROLE:
            return item["id"]
        if role == self.TITLE_ROLE:
            return item["title"]
        if role == self.PRICE_ROLE:
            return item["price"]
        if role == self.QUANTITY_ROLE:
            return item["quantity"]
        return None

    @Slot()
    def load_items(self):
        query = QSqlQuery()
        query.exec("SELECT id, title, price, quantity FROM stationery ORDER BY title")
        self.beginResetModel()
        self._items = []
        while query.next():
            self._items.append({
                "id": query.value(0),
                "title": query.value(1),
                "price": query.value(2),
                "quantity": query.value(3),
            })
        self.endResetModel()

    @Slot(str, float, int)
    def add_item(self, title, price, quantity):
        query = QSqlQuery()
        query.prepare("SELECT id, quantity FROM stationery WHERE title = ?")
        query.addBindValue(title)
        query.exec()

        if query.next():
            item_id = query.value(0)
            current_qty = query.value(1)
            query2 = QSqlQuery()
            query2.prepare("UPDATE stationery SET quantity = ?, price = ? WHERE id = ?")
            query2.addBindValue(current_qty + quantity)
            query2.addBindValue(price)
            query2.addBindValue(item_id)
            query2.exec()
        else:
            query3 = QSqlQuery()
            query3.prepare("INSERT INTO stationery (title, price, quantity) VALUES (?, ?, ?)")
            query3.addBindValue(title)
            query3.addBindValue(price)
            query3.addBindValue(quantity)
            query3.exec()

        self.load_items()

    @Slot(int, int)
    def decrease_quantity(self, item_id, count):
        query = QSqlQuery()
        query.prepare("UPDATE stationery SET quantity = quantity - ? WHERE id = ? AND quantity >= ?")
        query.addBindValue(count)
        query.addBindValue(item_id)
        query.addBindValue(count)
        query.exec()
        self.load_items()

    @Slot(int, int)
    def increase_quantity(self, item_id, count):
        query = QSqlQuery()
        query.prepare("UPDATE stationery SET quantity = quantity + ? WHERE id = ?")
        query.addBindValue(count)
        query.addBindValue(item_id)
        query.exec()
        self.load_items()

    @Slot(str)
    def filter_items(self, keyword):
        query = QSqlQuery()
        query.prepare("SELECT id, title, price, quantity FROM stationery WHERE title LIKE ? ORDER BY title")
        query.addBindValue(f"%{keyword}%")
        query.exec()
        self.beginResetModel()
        self._items = []
        while query.next():
            self._items.append({
                "id": query.value(0),
                "title": query.value(1),
                "price": query.value(2),
                "quantity": query.value(3),
            })
        self.endResetModel()

    @Slot(int, str, float, int)
    def edit_item(self, item_id, title, price, quantity):
        query = QSqlQuery()
        query.prepare("""
                UPDATE stationery 
                SET title = ?, price = ?, quantity = ? 
                WHERE id = ?
            """)
        query.addBindValue(title)
        query.addBindValue(price)
        query.addBindValue(quantity)
        query.addBindValue(item_id)
        query.exec()
        self.load_items()

    @Slot(int)
    def remove_item(self, item_id):
        query = QSqlQuery()
        query.prepare("DELETE FROM stationery WHERE id = ?")
        query.addBindValue(item_id)
        query.exec()
        self.load_items()
