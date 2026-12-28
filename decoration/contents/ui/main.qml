import QtQuick
import org.kde.kirigami as Kirigami
import org.kde.kwin.decoration

/* The window's tinted frame: a tall title bar and a thin edge, in one color with the window. */
Decoration {
    id: root

    readonly property int duration: Kirigami.Units.shortDuration
    readonly property bool moving: duration > 1
    readonly property bool active: decoration.client.active
    readonly property bool maximized: decoration.client.maximized
    // Not from DecorationOptions: KWin does not update that in windows that are already open.
    readonly property color surface: palette.window
    readonly property color ink: palette.windowText
    readonly property color accent: palette.highlight
    readonly property color danger: colorHelper.foreground(active, ColorHelper.NegativeText)
    readonly property real corner: maximized ? 0 : 20
    property var pressedGroup: null

    readonly property int titleHeight: 40
    readonly property int edge: 6
    readonly property int shadow: 40

    DecorationOptions {
        id: options
        deco: decoration
    }
    ColorHelper { id: colorHelper }
    SystemPalette { id: palette }

    BorderImage {
        anchors.fill: parent
        visible: !root.maximized
        opacity: root.active ? 1 : 0.6
        source: "shadow.svg"
        border { left: 60; right: 60; top: 60; bottom: 60 }
        Behavior on opacity { NumberAnimation { duration: root.duration * 2 } }
    }

    Rectangle {
        id: frame
        anchors.fill: parent
        anchors.leftMargin: root.maximized ? 0 : root.padding.left
        anchors.rightMargin: root.maximized ? 0 : root.padding.right
        anchors.topMargin: root.maximized ? 0 : root.padding.top
        anchors.bottomMargin: root.maximized ? 0 : root.padding.bottom
        color: root.surface
        radius: root.corner
        // Leave room around square client corners without widening the frame.
        bottomLeftRadius: Math.min(root.corner, 2 * root.edge)
        bottomRightRadius: bottomLeftRadius

        Item {
            id: titleBar
            width: parent.width
            height: root.titleHeight

            // In compact dialogs keep the group with Close, even in a left-handed layout.
            readonly property bool crowded: left.x + left.width + 8 > right.x
            readonly property bool closeOnLeft: left.segments.includes(DecorationOptions.DecorationButtonClose)

            TonalGroup {
                id: left
                x: buttons[0] === DecorationOptions.DecorationButtonMenu ? 10 : root.edge
                anchors.verticalCenter: parent.verticalCenter
                visible: !titleBar.crowded || titleBar.closeOnLeft
                buttons: options.titleButtonsLeft
            }

            Text {
                readonly property real start: left.visible ? left.x + left.width + 12 : 12
                readonly property real end: (right.visible ? right.x : parent.width) - 12
                readonly property real side: Math.max(start, parent.width - end)
                readonly property bool centered: implicitWidth <= parent.width - 2 * side
                x: centered ? (parent.width - width) / 2 : start
                width: centered ? implicitWidth : Math.max(0, end - x)
                visible: width >= Math.min(implicitWidth, 4 * font.pixelSize)
                anchors.verticalCenter: parent.verticalCenter
                text: decoration.client.caption
                textFormat: Text.PlainText
                font.family: options.titleFont.family
                font.pointSize: options.titleFont.pointSize
                font.italic: options.titleFont.italic
                font.weight: root.active ? Math.max(options.titleFont.weight, Font.DemiBold) : options.titleFont.weight
                color: root.ink
                opacity: root.active ? 1 : 0.72
                Behavior on opacity { NumberAnimation { duration: root.duration } }
                elide: Text.ElideMiddle
                renderType: Text.NativeRendering
            }

            TonalGroup {
                id: right
                anchors.right: parent.right
                anchors.rightMargin: root.edge
                anchors.verticalCenter: parent.verticalCenter
                visible: !titleBar.crowded || !titleBar.closeOnLeft
                buttons: options.titleButtonsRight
            }
        }
    }

    // Where dragging moves the window. KWin wants it without the shadow, and the strip above it resizes.
    Item {
        id: dragArea
        x: root.maximized ? 0 : root.edge
        y: x
        width: decoration.client.width
        height: root.titleHeight - y
        Component.onCompleted: decoration.installTitleItem(dragArea)
    }

    Component.onCompleted: {
        borders.setBorders(edge);
        borders.setTitle(titleHeight);
        maximizedBorders.setTitle(titleHeight);
        padding.setAllBorders(shadow);
    }
}
