import QtQuick
import org.kde.kirigami as Kirigami

// The colors are filled in by kde-expressive. Startup stages can be skipped.
Rectangle {
    id: root
    property int stage
    readonly property bool moving: Kirigami.Units.longDuration > 1
    readonly property bool showing: stage >= 2 && stage < 5
    color: "@surface@"

    gradient: Gradient {
        GradientStop { position: 0; color: "@surface_container_high@" }
        GradientStop { position: 1; color: "@surface@" }
    }

    Item {
        id: flower
        anchors.centerIn: parent
        width: Kirigami.Units.gridUnit * 10
        height: width
        opacity: root.showing ? 1 : 0
        scale: !root.moving || root.showing ? 1 : root.stage < 2 ? 0.6 : 1.18
        Behavior on opacity {
            enabled: root.moving
            NumberAnimation { duration: Kirigami.Units.longDuration }
        }
        Behavior on scale {
            NumberAnimation { duration: Kirigami.Units.veryLongDuration; easing.type: Easing.OutCubic }
        }

        // Assemble six rounded petals, then slowly breathe as the session starts.
        property real spread: root.showing ? 0 : width * 0.45
        Behavior on spread {
            enabled: root.moving
            NumberAnimation { duration: Kirigami.Units.veryLongDuration; easing.type: Easing.OutBack }
        }
        Item {
            anchors.fill: parent
            RotationAnimator on rotation {
                running: root.moving && root.showing
                from: 0; to: -360; duration: 18000; loops: Animation.Infinite
            }
            Repeater {
                model: 6
                delegate: Item {
                    required property int index
                    anchors.fill: parent
                    rotation: index * 60
                    Rectangle {
                        anchors.horizontalCenter: parent.horizontalCenter
                        y: -flower.spread
                        width: parent.width * 0.41
                        height: parent.height * 0.57
                        radius: width / 2
                        color: "@secondary_container@"
                    }
                }
            }
        }

        Image {
            anchors.centerIn: parent
            width: parent.width * 0.62
            height: width
            sourceSize: Qt.size(width, height)
            source: "cookie.svg"
            RotationAnimator on rotation {
                running: root.moving && root.showing
                from: 0; to: 360; duration: 4800; loops: Animation.Infinite
            }
            SequentialAnimation on scale {
                running: root.moving && root.showing
                loops: Animation.Infinite
                NumberAnimation { to: 0.84; duration: 900; easing.type: Easing.InOutSine }
                NumberAnimation { to: 1; duration: 900; easing.type: Easing.InOutSine }
            }
        }
    }
}
