import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0a0b12"

    Image {
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 14

        Image {
            source: "penguix-logo.png"
            Layout.preferredWidth: 180
            Layout.preferredHeight: 180
            Layout.alignment: Qt.AlignHCenter
            fillMode: Image.PreserveAspectFit
        }

        Text {
            text: "Penguix"
            color: "#f2b01e"
            font.pixelSize: 30
            font.bold: true
            Layout.alignment: Qt.AlignHCenter
        }

        TextField {
            id: userField
            placeholderText: "Username"
            Layout.preferredWidth: 320
            text: userModel.lastUser
            onAccepted: passwordField.forceActiveFocus()
        }

        TextField {
            id: passwordField
            placeholderText: "Password"
            echoMode: TextInput.Password
            Layout.preferredWidth: 320
            onAccepted: sddm.login(userField.text, passwordField.text, sessionModel.lastIndex)
        }

        ComboBox {
            id: sessionBox
            Layout.preferredWidth: 320
            model: sessionModel
            textRole: "name"
            currentIndex: sessionModel.lastIndex
        }

        Button {
            text: "Log In"
            Layout.preferredWidth: 320
            onClicked: sddm.login(userField.text, passwordField.text, sessionModel.lastIndex)
        }

        Text {
            id: message
            text: ""
            color: "#ff6b6b"
            Layout.alignment: Qt.AlignHCenter
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            message.text = "Login failed";
            passwordField.text = "";
        }
    }
}
