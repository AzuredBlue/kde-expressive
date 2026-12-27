import QtQuick
import org.kde.kwin.decoration

/* One segment of a connected button group. Hovering makes it a full pill, and pressing it makes it
 * squarer and wider while its neighbours give way. */
DecorationButton {
    id: button

    property var group: []
    function separates(type) {
        return type === undefined || type === DecorationOptions.DecorationButtonMenu
            || type === DecorationOptions.DecorationButtonExplicitSpacer
    }
    readonly property int indexInGroup: group.indexOf(buttonType)
    readonly property bool first: separates(group[indexInGroup - 1])
    readonly property bool last: separates(group[indexInGroup + 1])
    readonly property bool closes: buttonType === DecorationOptions.DecorationButtonClose
    readonly property bool maximizes: buttonType === DecorationOptions.DecorationButtonMaximizeRestore
    readonly property bool selected: toggled || (maximizes && decoration.client.maximized)

    readonly property real full: height / 2
    readonly property real inner: pressed ? 8 : hovered || selected ? full : 4
    readonly property real outer: pressed ? 8 : full
    readonly property color ink: !enabled ? Qt.alpha(root.ink, 0.38) : closes && (hovered || pressed) ? root.surface : root.ink

    readonly property var icons: ({
        [DecorationOptions.DecorationButtonMinimize]: "M7 12H17",
        [DecorationOptions.DecorationButtonClose]: "M8 8L16 16M16 8L8 16",
        [DecorationOptions.DecorationButtonMaximizeRestore]: decoration.client.maximized
            ? "M7 11.5A1.5 1.5 0 0 1 8.5 10H12.5A1.5 1.5 0 0 1 14 11.5V15.5A1.5 1.5 0 0 1 12.5 17H8.5A1.5 1.5 0 0 1 7 15.5ZM10.5 7H15A2 2 0 0 1 17 9V13.5"
            : "M7 9A2 2 0 0 1 9 7H15A2 2 0 0 1 17 9V15A2 2 0 0 1 15 17H9A2 2 0 0 1 7 15Z",
        [DecorationOptions.DecorationButtonKeepAbove]: "M7 13.5L12 8.5L17 13.5",
        [DecorationOptions.DecorationButtonKeepBelow]: "M7 10.5L12 15.5L17 10.5",
        [DecorationOptions.DecorationButtonShade]: "M7 8H17M8.5 15L12 11.5L15.5 15",
        [DecorationOptions.DecorationButtonOnAllDesktops]: "M12 9.5A2.5 2.5 0 0 1 12 14.5A2.5 2.5 0 0 1 12 9.5Z",
        [DecorationOptions.DecorationButtonQuickHelp]: "M9.5 9.5A2.5 2.5 0 1 1 12 12.5V13.5M12 16.5V16.6",
        [DecorationOptions.DecorationButtonApplicationMenu]: "M7 8H17M7 12H17M7 16H17"
    })

    height: 28
    width: pressed ? 44 : root.pressedGroup === group ? 32 : 36
    visible: group.includes(buttonType)

    onPressedChanged: root.pressedGroup = pressed ? group : null

    Behavior on width { enabled: root.moving; SpringAnimation { spring: 6; damping: 0.35; epsilon: 0.25 } }

    Rectangle {
        anchors.fill: parent
        color: button.closes && (button.hovered || button.pressed) ? root.danger
            : Qt.tint(root.surface, Qt.alpha(root.accent, button.pressed ? 0.5 : button.hovered || button.selected ? 0.44 : root.active ? 0.28 : 0.07))
        topLeftRadius: button.first ? button.outer : button.inner
        bottomLeftRadius: topLeftRadius
        topRightRadius: button.last ? button.outer : button.inner
        bottomRightRadius: topRightRadius

        Behavior on color { ColorAnimation { duration: root.duration } }
        Behavior on topLeftRadius { enabled: root.moving; SpringAnimation { spring: 6; damping: 0.35; epsilon: 0.25 } }
        Behavior on topRightRadius { enabled: root.moving; SpringAnimation { spring: 6; damping: 0.35; epsilon: 0.25 } }
    }

    Image {
        anchors.centerIn: parent
        scale: !root.moving ? 1 : button.pressed ? 0.9 : button.hovered ? 1.12 : 1
        rotation: root.moving && button.closes && button.hovered ? 90 : 0
        Behavior on scale { enabled: root.moving; SpringAnimation { spring: 5; damping: 0.4; epsilon: 0.01 } }
        Behavior on rotation { NumberAnimation { duration: root.duration * 1.5; easing.type: Easing.OutCubic } }
        width: 24
        height: 24
        sourceSize: Qt.size(48, 48)
        source: "data:image/svg+xml;utf8," + encodeURIComponent(
            `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="${button.icons[button.buttonType] ?? ""}" fill="none" stroke="rgb(${Math.round(button.ink.r * 255)},${Math.round(button.ink.g * 255)},${Math.round(button.ink.b * 255)})" stroke-opacity="${button.ink.a}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`)
    }
}
