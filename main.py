import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtQml import QQmlApplicationEngine, QQmlEngine
from PySide6.QtCore import qInstallMessageHandler, QtMsgType
from database import create_connection
from models.books_model import BooksModel
from models.stationery_model import StationeryModel
from models.cart_model import CartModel


if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Подключение к базе данных
    if not create_connection():
        sys.exit(-1)

    # Создаем модели
    books_model = BooksModel()
    stationery_model = StationeryModel()
    cart_model = CartModel(books_model, stationery_model)

    # Создаем движок QML
    engine = QQmlApplicationEngine()

    # Добавляем путь к корневой директории проекта
    # в список импорта QML, чтобы найти QtQuick.Controls и т.д.
    project_root = os.path.dirname(__file__)
    engine.addImportPath(project_root)

    engine.rootContext().setContextProperty("booksModel", books_model)
    engine.rootContext().setContextProperty("stationeryModel", stationery_model)
    engine.rootContext().setContextProperty("cartModel", cart_model)

    # Получаем абсолютный путь к папке QML
    qml_dir = os.path.join(project_root, "qml", "MainWindow.qml")

    # Загружаем главное окно
    engine.load(qml_dir)

    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())
