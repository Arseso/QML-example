import QtQuick
import QtQuick.Controls
import QtQuick.Window
import QtQuick.Layouts

ApplicationWindow {
    id: mainWindow
    width: 1300
    height: 700
    visible: true
    title: "Книжный магазин"
    color: "#f5f5f5"

    header: Rectangle {
        id: topMenu
        height: 60
        color: "#3f51b5"
        z: 1

        RowLayout {
            anchors.fill: parent
            anchors.margins: 10
            spacing: 20

            Text {
                text: "Книжный магазин"
                color: "white"
                font.pointSize: 18
                font.bold: true
                Layout.leftMargin: 20
                Layout.alignment: Qt.AlignVCenter
            }

            Item { Layout.fillWidth: true }

            Row {
                id: navigationButtons
                spacing: 15
                Layout.alignment: Qt.AlignVCenter

                Button {
                    text: "Книги"
                    background: Rectangle { color: parent.pressed ? "#5c6bc0" : "transparent"; radius: 5 }
                    contentItem: Text { text: parent.text; color: "white"; font.pointSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                    onClicked: stack.replace(Qt.resolvedUrl("BooksPage.qml"))
                }
                Button {
                    text: "Канцелярия"
                    background: Rectangle { color: parent.pressed ? "#5c6bc0" : "transparent"; radius: 5 }
                    contentItem: Text { text: parent.text; color: "white"; font.pointSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                    onClicked: stack.replace(Qt.resolvedUrl("StationeryPage.qml"))
                }
                Button {
                    text: "Корзина"
                    background: Rectangle { color: parent.pressed ? "#5c6bc0" : "transparent"; radius: 5 }
                    contentItem: Text { text: parent.text; color: "white"; font.pointSize: 12; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter }
                    onClicked: stack.replace(Qt.resolvedUrl("CartPage.qml"))
                }
            }

            Item { Layout.fillWidth: true }
        }
    }

    StackView {
        id: stack
        anchors.fill: parent
        anchors.topMargin: topMenu.height

        initialItem: Qt.resolvedUrl("BooksPage.qml")
        focus: true
    }
}