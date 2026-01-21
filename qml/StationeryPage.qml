import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Page {
    id: stationeryPage
    background: Rectangle { color: "#f5f5f5" }

    // Свойства для диалогов "Добавить несколько" и "Редактировать"
    property int selectedItemId: -1
    property string selectedItemTitle: ""
    property real selectedItemPrice: 0.0
    property int maxQuantity: 0

    // Свойства для диалога "Редактировать"
    property int editItemId: -1
    property string editTitle: ""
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
                text: "Канцелярские товары"
                font.pointSize: 24
                font.bold: true
                color: "#333333"
            }

            Item { Layout.fillWidth: true }

            Button {
                text: "Добавить товар"
                onClicked: addDialog.open()
                palette.button: "#7986cb"
                palette.buttonText: "white"
                font.bold: true
            }
        }

        TextField {
            id: filterField
            Layout.fillWidth: true
            placeholderText: "Фильтр по названию..."
            onTextChanged: stationeryModel.filter_items(text)
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ListView {
                id: stationeryList
                model: stationeryModel
                width: parent.width
                spacing: 8

                delegate: Rectangle {
                    width: stationeryList.width
                    height: 60
                    color: index % 2 === 0 ? "#ffffff" : "#eeeeee"
                    radius: 10
                    visible: quantity > 0
                    border.color: "#cccccc"
                    border.width: 1

                    RowLayout {
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.bottom: parent.bottom
                        anchors.topMargin: 10

                        spacing: 20
                        Layout.maximumHeight: parent.height

                        Layout.alignment: Qt.AlignTop

                        Text { text: title; Layout.preferredWidth: 250; font.pointSize: 16; color: "#333333"; elide: Text.ElideRight; Layout.alignment: Qt.AlignTop }
                        Text { text: price.toFixed(2) + " ₽"; Layout.preferredWidth: 80; font.pointSize: 16; font.bold: true; color: "#2e7d32"; Layout.alignment: Qt.AlignTop }
                        Text { text: quantity + " шт."; Layout.preferredWidth: 80; font.pointSize: 16; color: quantity < 5 ? "#d32f2f" : "#555555"; Layout.alignment: Qt.AlignTop }

                        Item { Layout.fillWidth: true }

                        Button {
                            text: "В корзину (1)"
                            enabled: quantity > 0
                            onClicked: cartModel.addToCart("stationery", model.id, model.title, model.price, 1)
                            palette.button: "#ffab91"
                            palette.buttonText: "white"
                            font.bold: true
                            Layout.alignment: Qt.AlignTop
                        }

                        Button {
                            text: "Добавить несколько"
                            enabled: quantity > 0
                            onClicked: {
                                stationeryPage.selectedItemId = model.id
                                stationeryPage.selectedItemTitle = model.title
                                stationeryPage.selectedItemPrice = model.price
                                stationeryPage.maxQuantity = quantity
                                addMultipleDialog.open()
                            }
                            Layout.alignment: Qt.AlignTop
                        }

                        Button {
                            text: "Редактировать"
                            onClicked: {
                                stationeryPage.editItemId = model.id
                                stationeryPage.editTitle = model.title
                                stationeryPage.editPrice = model.price
                                stationeryPage.editQuantity = model.quantity
                                editDialog.open()
                            }
                            palette.button: "#64b5f6" // Голубой
                            palette.buttonText: "white"
                            font.bold: true
                            Layout.alignment: Qt.AlignTop
                        }

                        Button {
                            text: "Удалить"
                            onClicked: stationeryModel.remove_item(model.id)
                            palette.button: "#e57373"
                            palette.buttonText: "white"
                            font.bold: true
                            Layout.alignment: Qt.AlignTop
                        }
                    }
                }
            }
        }
    }

    Dialog {
        id: addDialog
        title: "Добавить новый товар"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 10
            padding: 10

            TextField { id: titleField; placeholderText: "Название"; width: 300 }
            TextField { id: priceField; placeholderText: "Цена"; inputMethodHints: Qt.ImhDigitsOnly; width: 150 }
            TextField { id: quantityField; placeholderText: "Количество"; inputMethodHints: Qt.ImhDigitsOnly; width: 150 }
        }

        onAccepted: {
            if (titleField.text !== "" && priceField.text !== "" && quantityField.text !== "") {
                stationeryModel.add_item(titleField.text, parseFloat(priceField.text), parseInt(quantityField.text))
                titleField.text = ""; priceField.text = ""; quantityField.text = ""
            }
        }
    }

    Dialog {
        id: editDialog
        title: "Редактировать товар"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 10
            padding: 10

            TextField { id: editTitleField; placeholderText: "Название"; width: 300; text: stationeryPage.editTitle }
            TextField { id: editPriceField; placeholderText: "Цена"; inputMethodHints: Qt.ImhDigitsOnly; width: 150; text: stationeryPage.editPrice.toFixed(2) }
            TextField { id: editQuantityField; placeholderText: "Количество"; inputMethodHints: Qt.ImhDigitsOnly; width: 150; text: stationeryPage.editQuantity.toString() }
        }

        onAccepted: {
            if (editTitleField.text === "") return
            let price = parseFloat(editPriceField.text); if (isNaN(price)) price = 0
            let qty = parseInt(editQuantityField.text); if (isNaN(qty)) qty = 0

            stationeryModel.edit_item(
                stationeryPage.editItemId,
                editTitleField.text,
                price,
                qty
            )
        }
    }

    Dialog {
        id: addMultipleDialog
        title: "Добавить несколько товаров"
        modal: true
        standardButtons: Dialog.Ok | Dialog.Cancel

        Column {
            spacing: 10
            padding: 10

            Text { text: "Добавление: " + stationeryPage.selectedItemTitle }
            Text { text: "В наличии на складе: " + stationeryPage.maxQuantity + " шт." }

            TextField {
                id: multipleQuantityField
                placeholderText: "Количество"
                inputMethodHints: Qt.ImhDigitsOnly
                width: 150
            }
        }

        onAccepted: {
            let count = parseInt(multipleQuantityField.text)

            if (count > 0 && count <= stationeryPage.maxQuantity) {
                cartModel.addToCart("stationery", stationeryPage.selectedItemId, stationeryPage.selectedItemTitle, stationeryPage.selectedItemPrice, count)
                multipleQuantityField.text = ""
            } else if (count > stationeryPage.maxQuantity) {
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
            text: "Вы пытаетесь добавить " + multipleQuantityField.text + " шт., но на складе есть только " + stationeryPage.maxQuantity + " шт. Пожалуйста, введите корректное количество."
            wrapMode: Text.WordWrap
            padding: 10
        }

        onAccepted: multipleQuantityField.text = ""
    }
}