from PySide6.QtSql import QSqlDatabase, QSqlQuery
from PySide6.QtWidgets import QMessageBox

DB_NAME = "bookstore.db"

def create_connection():
    db = QSqlDatabase.addDatabase("QSQLITE")
    db.setDatabaseName(DB_NAME)
    if not db.open():
        QMessageBox.critical(None, "Ошибка", "Не удалось открыть базу данных!")
        return False

    query = QSqlQuery()

    # Таблица книг
    query.exec("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            title TEXT NOT NULL,
            genre TEXT,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    # Таблица канцелярии
    query.exec("""
        CREATE TABLE IF NOT EXISTS stationery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    # Таблица корзины
    query.exec("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
    """)

    query.exec("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_date TEXT,
            total_amount REAL
        )
    """)

    query.exec("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_type TEXT, -- 'book' или 'stationery'
            item_title TEXT,
            item_price REAL,
            quantity INTEGER,
            FOREIGN KEY (order_id) REFERENCES orders (id)
        )
    """)

    add_test_data()
    print("База данных успешно инициализирована")
    return True

def add_test_data():
    query = QSqlQuery()
    # Книги
    query.exec("SELECT COUNT(*) FROM books")
    if query.next() and query.value(0) == 0:
        books = [
            ("Рэй Брэдбери", "451° по Фаренгейту", "Фантастика", 500, 10),
            ("Фёдор Достоевский", "Преступление и наказание", "Классика", 450, 5),
            ("Дж. Р. Р. Толкин", "Властелин колец", "Фэнтези", 800, 7),
            ("Джордж Оруэлл", "1984", "Антиутопия", 550, 6),
        ]
        for b in books:
            query.prepare("INSERT INTO books (author, title, genre, price, quantity) VALUES (?, ?, ?, ?, ?)")
            for i, val in enumerate(b):
                query.bindValue(i, val)
            query.exec()
    # Канцелярия
    query.exec("SELECT COUNT(*) FROM stationery")
    if query.next() and query.value(0) == 0:
        items = [
            ("Ручка гелевая", 50, 30),
            ("Тетрадь 96 л.", 80, 25),
            ("Карандаш HB", 20, 40),
            ("Блокнот кожаный", 250, 8),
        ]
        for s in items:
            query.prepare("INSERT INTO stationery (title, price, quantity) VALUES (?, ?, ?)")
            for i, val in enumerate(s):
                query.bindValue(i, val)
            query.exec()