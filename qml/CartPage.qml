import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Page {
    id: cartPage
    background: Rectangle { color: "#f5f5f5" }

    property real successfulCheckoutPrice: 0.0

    Connections {
        target: cartModel
        onCheckoutSuccess: {
            checkoutSuccessDialog.open()
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 15

        Text {
            text: "Корзина"
            font.pointSize: 24
            font.bold: true
            color: "#333333"
            Layout.alignment: Qt.AlignHCenter
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true

            ListView {
                id: cartList
                model: cartModel
                width: parent.width
                spacing: 8

                delegate: Rectangle {
                    width: cartList.width
                    height: 60
                    color: index % 2 === 0 ? "#ffffff" : "#eeeeee"
                    radius: 10
                    border.color: "#cccccc"
                    border.width: 1

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 15
                        spacing: 15

                        Text { text: title; Layout.preferredWidth: 250; font.pointSize: 16; color: "#333333"; elide: Text.ElideRight; Layout.alignment: Qt.AlignVCenter }
                        Text { text: price.toFixed(2) + " ₽"; Layout.preferredWidth: 80; font.pointSize: 16; font.bold: true; color: "#2e7d32"; Layout.alignment: Qt.AlignVCenter }
                        Text { text: "(" + item_type + ")"; Layout.preferredWidth: 80; font.pointSize: 14; color: "#777777"; Layout.alignment: Qt.AlignVCenter }

                        Item { Layout.preferredWidth: 15 }

                        Button {
                            text: "—"
                            width: 30; height: 30
                            Layout.alignment: Qt.AlignVCenter
                            onClicked: cartModel.decreaseCartQuantity(model.id)
                            palette.button: "#bbbbbb"
                            palette.buttonText: "black"
                            font.bold: true
                            enabled: model.quantity > 0
                        }

                        Text {
                            text: quantity + " шт."
                            Layout.preferredWidth: 40
                            font.pointSize: 16
                            Layout.alignment: Qt.AlignVCenter
                        }

                        Button {
                            text: "+"
                            width: 30; height: 30
                            Layout.alignment: Qt.AlignVCenter
                            onClicked: cartModel.increaseCartQuantity(model.id)
                            palette.button: "#a5d6a7"
                            palette.buttonText: "black"
                            font.bold: true
                        }

                        Item { Layout.fillWidth: true }

                        Button {
                            text: "Удалить"
                            onClicked: cartModel.removeItem(id)
                            palette.button: "#e57373"
                            palette.buttonText: "white"
                            font.bold: true
                            Layout.alignment: Qt.AlignVCenter
                        }
                    }
                }
            }
        }

        Rectangle {
            Layout.fillWidth: true
            height: 60
            color: "#e8eaf6"
            radius: 10
            border.color: "#c5cae9"
            border.width: 1

            RowLayout {
                anchors.centerIn: parent
                spacing: 40

                Text {
                    text: "Итоговая сумма: " + cartModel.totalPrice().toFixed(2) + " ₽"
                    font.pointSize: 18
                    font.bold: true
                    color: "#3f51b5"
                }

                Button {
                    text: "Оформить заказ"
                    onClicked: {
                        if (cartModel.totalPrice() > 0) {
                            checkoutConfirmDialog.open()
                        }
                    }
                    palette.button: "#4caf50"
                    palette.buttonText: "white"
                    font.bold: true
                }

                Button {
                    text: "Очистить корзину"
                    onClicked: cartModel.clearCart()
                    palette.button: "#ffab91"
                    palette.buttonText: "white"
                    font.bold: true
                }
            }
        }
    }

    Dialog {
        id: checkoutConfirmDialog
        title: "Подтверждение заказа"
        modal: true
        standardButtons: Dialog.Yes | Dialog.No

        Text {
            text: "Вы уверены, что хотите оформить заказ на сумму " + cartModel.totalPrice().toFixed(2) + " ₽?"
            padding: 10
        }

        onAccepted: {
            cartModel.checkout()
        }
    }

    Dialog {
        id: checkoutSuccessDialog
        title: "Заказ оформлен!"
        modal: true
        standardButtons: Dialog.Ok
        width: 380
        height: 220

        ColumnLayout {
            anchors.fill: parent // Заполняем все доступное пространство диалога
            anchors.margins: 15
            spacing: 10

            Text {
                text: "Ваш заказ успешно оформлен."
                font.pointSize: 14
                font.bold: true
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Text {
                text: "Чек и детали покупки отправлены на вашу электронную почту."
                font.pointSize: 12
                color: "#555555"
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
            }

            Text {
                text: "Итоговая сумма: " + cartPage.successfulCheckoutPrice.toFixed(2) + " ₽"
                font.pointSize: 14
                font.bold: true
                Layout.fillWidth: true
                color: "#2e7d32"
                visible: cartPage.successfulCheckoutPrice > 0
            }
        }
    }
}