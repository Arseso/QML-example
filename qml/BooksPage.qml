import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Page {
    id: booksPage
    background: Rectangle { color: "#f5f5f5" }

    // Свойства для диалогов "Добавить несколько" и "Редактировать"
    property int selectedBookId: -1
    property string selectedBookTitle: ""
    property real selectedBookPrice: 0.0
    property int maxQuantity: 0

    // Свойства для диалога "Редактировать"
    property int editBookId: -1
    property string editAuthor: ""
    property string editTitle: ""
    property string editGenre: ""
    property real editPrice: 0.0
    property int editQuantity: 0

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 15

        RowLayout {
            Layout.fillWidth: true
            Layout.alignment: Qt.AlignHCenter

            Text {
                text: "Список книг"
                font.pointSize: 24
                font.bold: true
                color: "#333333"
            }

            Item { Layout.fillWidth: true }

            Button {
                text: "Добавить книгу"
                onClicked: addDialog.open()
                palette.button: "#7986cb"
                palette.buttonText: "white"
                font.bold: true
            }
        }

        TextField {
            id: filterField
            Layout.fillWidth: true
            placeholderText: "Фильтр по названию или жанру..."
            onTextChanged: booksModel.filter_books(text)
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ListView {
                id: booksList
                model: booksModel
                width: parent.width
                spacing: 8

                delegate: Rectangle {
                    width: booksList.width
                    height: 60
                    color: index % 2 === 0 ? "#ffffff" : "#eeeeee"
                    radius: 10
                    visible: quantity > 0
                    border.color: "#cccccc"
                    border.width: 1

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 20

                        Layout.alignment: Qt.AlignVCenter

                        Text { text: title; Layout.preferredWidth: 200; Layout.alignment: Qt.AlignVCenter; /* ... */ }
                        Text { text: author; Layout.preferredWidth: 150; Layout.alignment: Qt.AlignVCenter; /* ... */ }
                        Text { text: genre; Layout.preferredWidth: 100; Layout.alignment: Qt.AlignVCenter; /* ... */ }
                        Text { text: price.toFixed(2) + " ₽"; Layout.preferredWidth: 80; Layout.alignment: Qt.AlignVCenter; /* ... */ }
                        Text { text: quantity + " шт."; Layout.preferredWidth: 80; Layout.alignment: Qt.AlignVCenter; /* ... */ }

                        Item { Layout.fillWidth: true }

                        Button {
                            text: "В корзину (1)"
                            Layout.alignment: Qt.AlignVCenter
                            enabled: quantity > 0
                            onClicked: cartModel.addToCart("book", model.id, model.title, model.price, 1)
                            palette.button: "#ffab91"
                            palette.buttonText: "white"
                            font.bold: true
                        }

                        Button {
                            text: "Добавить несколько"
                            Layout.alignment: Qt.AlignVCenter
                            enabled: quantity > 0
                            onClicked: {
                                booksPage.selectedBookId = model.id
                                booksPage.selectedBookTitle = model.title
                                booksPage.selectedBookPrice = model.price
                                booksPage.maxQuantity = quantity
                                addMultipleDialog.open()
                            }
                        }

                        Button {
                            text: "Редактировать"
                            onClicked: {
                                booksPage.editBookId = model.id
                                booksPage.editAuthor = model.author
                                booksPage.editTitle = model.title
                                booksPage.editGenre = model.genre
                                booksPage.editPrice = model.price
                                booksPage.editQuantity = model.quantity
                                editDialog.open()
                            }
                            palette.button: "#64b5f6"
                            palette.buttonText: "white"
                            font.bold: true
                            Layout.alignment: Qt.AlignVCenter
                        }

                        Button {
                            text: "Удалить"
                            Layout.alignment: Qt.AlignVCenter
                            onClicked: booksModel.remove_book(model.id)
                            palette.button: "#e57373"
                            palette.buttonText: "white"
                            font.bold: true
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: addDialog
        title: "Добавить книгу"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 8
            padding: 12
            TextField { id: authorField; placeholderText: "Автор"; width: 360 }
            TextField { id: titleField; placeholderText: "Название"; width: 360 }
            TextField { id: genreField; placeholderText: "Жанр"; width: 360 }
            TextField { id: priceField; placeholderText: "Цена"; inputMethodHints: Qt.ImhDigitsOnly; width: 180 }
            TextField { id: quantityField; placeholderText: "Количество"; inputMethodHints: Qt.ImhDigitsOnly; width: 180 }
        }

        onAccepted: {
            if (titleField.text === "" || authorField.text === "") return
            let price = parseFloat(priceField.text); if (isNaN(price)) price = 0
            let qty = parseInt(quantityField.text); if (isNaN(qty)) qty = 1
            booksModel.add_book(authorField.text, titleField.text, genreField.text, price, qty)
            authorField.text = ""; titleField.text = ""; genreField.text = ""; priceField.text = ""; quantityField.text = ""
        }
    }

    Dialog {
        id: addMultipleDialog
        title: "Добавить несколько книг"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 10
            padding: 10

            Text { text: "Добавление: " + booksPage.selectedBookTitle }
            Text { text: "В наличии на складе: " + booksPage.maxQuantity + " шт." }

            TextField {
                id: multipleQuantityField
                placeholderText: "Введите количество"
                inputMethodHints: Qt.ImhDigitsOnly
                width: 150
            }
        }

        onAccepted: {
            let count = parseInt(multipleQuantityField.text)

            if (count > 0 && count <= booksPage.maxQuantity) {
                cartModel.addToCart("book", booksPage.selectedBookId, booksPage.selectedBookTitle, booksPage.selectedBookPrice, count)
                multipleQuantityField.text = ""
            } else if (count > booksPage.maxQuantity) {
                warningDialog.open()
            } else {
                console.log("Неверное количество")
            }
        }
    }

    Dialog {
        id: warningDialog
        title: "Предупреждение"
        modal: true
        standardButtons: Dialog.Ok
        width: 300

        Text {
            text: "Вы пытаетесь добавить " + multipleQuantityField.text + " шт., но на складе есть только " + booksPage.maxQuantity + " шт. Пожалуйста, введите корректное количество."
            wrapMode: Text.WordWrap
            padding: 10
        }

        onAccepted: multipleQuantityField.text = ""
    }

    Dialog {
        id: editDialog
        title: "Редактировать книгу"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 8
            padding: 12
            TextField { id: editAuthorField; placeholderText: "Автор"; width: 360; text: booksPage.editAuthor }
            TextField { id: editTitleField; placeholderText: "Название"; width: 360; text: booksPage.editTitle }
            TextField { id: editGenreField; placeholderText: "Жанр"; width: 360; text: booksPage.editGenre }
            TextField { id: editPriceField; placeholderText: "Цена"; inputMethodHints: Qt.ImhDigitsOnly; width: 180; text: booksPage.editPrice.toFixed(2) }
            TextField { id: editQuantityField; placeholderText: "Количество"; inputMethodHints: Qt.ImhDigitsOnly; width: 180; text: booksPage.editQuantity.toString() }
        }

        onAccepted: {
            if (editTitleField.text === "" || editAuthorField.text === "") return
            let price = parseFloat(editPriceField.text); if (isNaN(price)) price = 0
            let qty = parseInt(editQuantityField.text); if (isNaN(qty)) qty = 0

            booksModel.edit_book(
                booksPage.editBookId,
                editAuthorField.text,
                editTitleField.text,
                editGenreField.text,
                price,
                qty
            )
        }
    }
}