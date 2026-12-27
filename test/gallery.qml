// The QtQuick half of the gallery. The output path is the last command line argument.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.ApplicationWindow {
    id: win
    width: 960
    height: 560
    visible: true

    Rectangle {
        id: page
        anchors.fill: parent
        color: Kirigami.Theme.backgroundColor
    }

    ColumnLayout {
        parent: page
        anchors.fill: parent
        anchors.margins: 20
        spacing: 14

        RowLayout {
            spacing: 10
            QQC2.Button { text: "Button" }
            QQC2.Button { text: "Highlighted"; highlighted: true }
            QQC2.Button { text: "Checked"; checkable: true; checked: true }
            QQC2.Button { text: "Flat"; flat: true }
            QQC2.Button { text: "Focus"; focus: true; focusReason: Qt.TabFocusReason; Component.onCompleted: forceActiveFocus(Qt.TabFocusReason) }
            QQC2.Button { text: "Disabled"; enabled: false }
            QQC2.ToolButton { icon.name: "edit-copy" }
            QQC2.ToolButton { icon.name: "format-text-bold"; checkable: true; checked: true }
            QQC2.Button { text: "On + press"; checkable: true; checked: true; down: true }
        }
        RowLayout {
            spacing: 10
            QQC2.TextField { text: "Text field" }
            QQC2.TextField { placeholderText: "Placeholder" }
            Kirigami.SearchField {}
            QQC2.ComboBox { model: ["Combo box"] }
            QQC2.SpinBox { value: 42 }
        }
        RowLayout {
            spacing: 16
            QQC2.CheckBox { text: "Checked"; checked: true }
            QQC2.CheckBox { text: "Unchecked" }
            QQC2.RadioButton { text: "On"; checked: true }
            QQC2.RadioButton { text: "Off" }
            QQC2.Switch { text: "On"; checked: true }
            QQC2.Switch { text: "Off" }
            QQC2.Switch { text: "Pressed"; down: true }
            QQC2.Switch { text: "Disabled"; enabled: false }
        }
        RowLayout {
            spacing: 16
            QQC2.Slider { value: 0.6; Layout.preferredWidth: 260 }
            QQC2.ProgressBar { value: 0.6; Layout.preferredWidth: 260 }
            QQC2.Slider { value: 0.4; pressed: true; Layout.preferredWidth: 260 }
        }
        RowLayout {
            spacing: 16
            QQC2.RangeSlider { first.value: 0.2; second.value: 0.8; Layout.preferredWidth: 260 }
            QQC2.ScrollBar { orientation: Qt.Horizontal; size: 0.5; Layout.preferredWidth: 180 }
            QQC2.ScrollBar { orientation: Qt.Horizontal; size: 0.5; pressed: true; Layout.preferredWidth: 180 }
        }
        QQC2.TabBar {
            Layout.fillWidth: true
            QQC2.TabButton { text: "First" }
            QQC2.TabButton { text: "Second" }
            QQC2.TabButton { text: "Third" }
        }
        RowLayout {
            spacing: 16
            Layout.fillHeight: true
            ListView {
                Layout.preferredWidth: 280
                Layout.fillHeight: true
                model: ["Normal row", "Selected row", "Another row"]
                delegate: QQC2.ItemDelegate {
                    required property string modelData
                    required property int index
                    width: ListView.view.width
                    text: modelData
                    icon.name: "folder"
                    highlighted: index === 1
                }
            }
            ColumnLayout {
                Layout.alignment: Qt.AlignTop
                Layout.fillWidth: true
                Kirigami.InlineMessage { Layout.fillWidth: true; visible: true; text: "Information message" }
                Kirigami.InlineMessage { Layout.fillWidth: true; visible: true; type: Kirigami.MessageType.Error; text: "Error message" }
                Kirigami.Card {
                    Layout.fillWidth: true
                    contentItem: QQC2.Label { text: "Card" }
                }
                Kirigami.Chip { text: "Chip" }
                Kirigami.Heading { level: 2; text: "Folder settings" }
                QQC2.SearchField { placeholderText: "Search folders" }
            }
        }
    }

    Timer {
        interval: 1200
        running: true
        onTriggered: page.grabToImage(result => {
            const args = Qt.application.arguments;
            Qt.exit(result.saveToFile(args[args.length - 1]) ? 0 : 1);
        })
    }
}
