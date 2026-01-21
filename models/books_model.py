from PySide6.QtCore import Qt, QAbstractListModel, QModelIndex, Slot
from PySide6.QtSql import QSqlQuery

class BooksModel(QAbstractListModel):
    ID_ROLE = Qt.UserRole + 1
    AUTHOR_ROLE = Qt.UserRole + 2
    TITLE_ROLE = Qt.UserRole + 3
    GENRE_ROLE = Qt.UserRole + 4
    PRICE_ROLE = Qt.UserRole + 5
    QUANTITY_ROLE = Qt.UserRole + 6

    def __init__(self):
        super().__init__()
        self._books = []
        self.load_books()

    def roleNames(self):
        return {
            self.ID_ROLE: b"id",
            self.AUTHOR_ROLE: b"author",
            self.TITLE_ROLE: b"title",
            self.GENRE_ROLE: b"genre",
            self.PRICE_ROLE: b"price",
            self.QUANTITY_ROLE: b"quantity",
        }

    def rowCount(self, parent=QModelIndex()):
        return len(self._books)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        book = self._books[index.row()]
        if role == self.ID_ROLE:
            return book["id"]
        if role == self.AUTHOR_ROLE:
            return book["author"]
        if role == self.TITLE_ROLE:
            return book["title"]
        if role == self.GENRE_ROLE:
            return book["genre"]
        if role == self.PRICE_ROLE:
            return book["price"]
        if role == self.QUANTITY_ROLE:
            return book["quantity"]
        return None

    @Slot()
    def load_books(self):
        query = QSqlQuery()
        query.exec("SELECT id, author, title, genre, price, quantity FROM books ORDER BY title")
        self.beginResetModel() # /Q
        self._books = []
        while query.next():
            self._books.append({
                "id": query.value(0),
                "author": query.value(1),
                "title": query.value(2),
                "genre": query.value(3),
                "price": query.value(4),
                "quantity": query.value(5),
            })
        self.endResetModel()

    @Slot(str, str, str, float, int)
    def add_book(self, author, title, genre, price, quantity):
        # Проверяем, есть ли такая книга
        query = QSqlQuery()
        query.prepare(
            "SELECT id, quantity FROM books WHERE title = ? AND author = ? AND genre = ?"
        )
        query.addBindValue(title)
        query.addBindValue(author)
        query.addBindValue(genre)
        query.exec()

        if query.next():
            # Книга уже есть, обновляем количество и цену
            book_id = query.value(0)
            current_qty = query.value(1)
            query2 = QSqlQuery()
            query2.prepare(
                "UPDATE books SET quantity = ?, price = ? WHERE id = ?"
            )
            query2.addBindValue(current_qty + quantity)
            query2.addBindValue(price)  # обновляем на новую цену
            query2.addBindValue(book_id)
            query2.exec()
        else:
            # Книга новая, вставляем как обычно
            query3 = QSqlQuery()
            query3.prepare(
                "INSERT INTO books (author, title, genre, price, quantity) VALUES (?, ?, ?, ?, ?)"
            )
            query3.addBindValue(author)
            query3.addBindValue(title)
            query3.addBindValue(genre)
            query3.addBindValue(price)
            query3.addBindValue(quantity)
            query3.exec()

        # Перезагружаем список
        self.load_books()

    @Slot(int, int)
    def decrease_quantity(self, book_id, count):
        query = QSqlQuery()
        query.prepare("UPDATE books SET quantity = quantity - ? WHERE id = ? AND quantity >= ?")
        query.addBindValue(count)
        query.addBindValue(book_id)
        query.addBindValue(count)
        query.exec()
        #query2 = QSqlQuery()
        #query2.prepare("DELETE FROM books WHERE id = ? AND quantity <= 0")
        #query2.addBindValue(book_id)
        #query2.exec()
        self.load_books()

    @Slot(int, int)
    def increase_quantity(self, book_id, count):
        query = QSqlQuery()
        query.prepare("UPDATE books SET quantity = quantity + ? WHERE id = ?")
        query.addBindValue(count)
        query.addBindValue(book_id)
        query.exec()
        self.load_books()

    @Slot(str)
    def filter_books(self, keyword):
        query = QSqlQuery()
        query.prepare("""
            SELECT id, author, title, genre, price, quantity 
            FROM books 
            WHERE title LIKE ? OR genre LIKE ? 
            ORDER BY title
        """)
        query.addBindValue(f"%{keyword}%")
        query.addBindValue(f"%{keyword}%")
        query.exec()
        self.beginResetModel()
        self._books = []
        while query.next():
            self._books.append({
                "id": query.value(0),
                "author": query.value(1),
                "title": query.value(2),
                "genre": query.value(3),
                "price": query.value(4),
                "quantity": query.value(5),
            })
        self.endResetModel()

    @Slot(int, str, str, str, float, int)
    def edit_book(self, book_id, author, title, genre, price, quantity):
        query = QSqlQuery()
        query.prepare("""
                UPDATE books 
                SET author = ?, title = ?, genre = ?, price = ?, quantity = ? 
                WHERE id = ?
            """)
        query.addBindValue(author)
        query.addBindValue(title)
        query.addBindValue(genre)
        query.addBindValue(price)
        query.addBindValue(quantity)
        query.addBindValue(book_id)
        query.exec()
        self.load_books()

    @Slot(int)
    def remove_book(self, book_id):
        query = QSqlQuery()
        query.prepare("DELETE FROM books WHERE id = ?")
        query.addBindValue(book_id)
        query.exec()
        self.load_books()
