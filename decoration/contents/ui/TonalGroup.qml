import QtQuick
import org.kde.kwin.decoration

ButtonGroup {
    id: row

    // The connected segments that this window shows, without the window icon and spacers
    readonly property var segments: Array.from(buttons).filter(type =>
        type === DecorationOptions.DecorationButtonQuickHelp ? decoration.client.providesContextHelp
        : type === DecorationOptions.DecorationButtonApplicationMenu ? decoration.client.hasApplicationMenu
        : type !== DecorationOptions.DecorationButtonMenu && type !== DecorationOptions.DecorationButtonExplicitSpacer)

    component Segment: TonalButton { group: row.segments }

    height: 26
    spacing: 2
    explicitSpacer: 8
    menuButton: Component { MenuButton { width: 20; height: 26 } }
    appMenuButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonApplicationMenu } }
    minimizeButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonMinimize } }
    maximizeButton: Component { Segment { objectName: "maximizeButton"; buttonType: DecorationOptions.DecorationButtonMaximizeRestore } }
    keepBelowButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonKeepBelow } }
    keepAboveButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonKeepAbove } }
    helpButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonQuickHelp } }
    shadeButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonShade } }
    allDesktopsButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonOnAllDesktops } }
    closeButton: Component { Segment { buttonType: DecorationOptions.DecorationButtonClose } }
}
