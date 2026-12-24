// BotonPrincipal (4.2) — la acción principal de un diálogo, una tarjeta o un panel («Guardar la ficha», «Confirmar»,
// «Aplicar»): relleno del acento del tema y texto en su color de contraste, para que se distinga a simple vista de los
// botones secundarios. Hace falta porque con el estilo Kvantum el `highlighted` de un Button de QQC2 no pinta nada.
// Se aviva al pasar el ratón, se oscurece al pulsar, lleva un anillo con el foco del teclado y se apaga si está
// deshabilitado. 4.7: si el acento del tema se confunde con el color de los errores (Lliphi Oscuro), el relleno es el
// color del texto y lo escrito, el del fondo (`EstiloSeleccion.acento`): «Guardar» no debe leerse como un error. Con `accion` (una Accion de Python) sigue su texto, icono y habilitado y la dispara, como BotonAccion.
//     BotonPrincipal { text: "Guardar la ficha"; icon.name: "document-save"; onClicked: … }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

QQC2.Button {
    id: raiz
    property QtObject accion: null
    // 4.7: el relleno y el color de lo escrito encima (el acento del tema, o el del texto si aquel parece un error)
    readonly property bool neutro: EstiloSeleccion.confuso(Kirigami.Theme.highlightColor)
    readonly property color relleno: EstiloSeleccion.acento(Kirigami.Theme.highlightColor)
    readonly property color tinta: EstiloSeleccion.sobreAcento(Kirigami.Theme.highlightColor, Kirigami.Theme.highlightedTextColor, Kirigami.Theme.backgroundColor)

    text: accion ? accion.textoPlano : ""
    icon.name: accion ? accion.icono : ""
    enabled: accion ? accion.habilitada : true
    onClicked: if (accion) accion.disparar()
    Accessible.name: text

    hoverEnabled: true
    leftPadding: Kirigami.Units.largeSpacing + Kirigami.Units.smallSpacing
    rightPadding: Kirigami.Units.largeSpacing + Kirigami.Units.smallSpacing
    topPadding: Kirigami.Units.smallSpacing + Kirigami.Units.smallSpacing / 2
    bottomPadding: Kirigami.Units.smallSpacing + Kirigami.Units.smallSpacing / 2

    background: Rectangle {
        implicitHeight: Kirigami.Units.gridUnit * 1.75
        radius: Kirigami.Units.cornerRadius
        color: !raiz.enabled ? Kirigami.ColorUtils.tintWithAlpha(Kirigami.Theme.backgroundColor, raiz.relleno, 0.35)
             : raiz.down ? (raiz.neutro ? Kirigami.ColorUtils.linearInterpolation(raiz.relleno, raiz.tinta, 0.28) : Qt.darker(raiz.relleno, 1.18))
             : raiz.hovered ? (raiz.neutro ? Kirigami.ColorUtils.linearInterpolation(raiz.relleno, raiz.tinta, 0.14) : Qt.lighter(raiz.relleno, 1.10))
             : raiz.relleno
        border.width: raiz.visualFocus ? 2 : 0
        border.color: Kirigami.ColorUtils.linearInterpolation(raiz.relleno, raiz.tinta, 0.6)
        Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
    }
    contentItem: RowLayout {
        spacing: Kirigami.Units.smallSpacing
        Item { Layout.fillWidth: true }
        Kirigami.Icon {
            visible: raiz.icon.name !== ""
            source: raiz.icon.name
            color: raiz.tinta
            isMask: true
            implicitWidth: Kirigami.Units.iconSizes.small
            implicitHeight: implicitWidth
        }
        QQC2.Label {
            text: raiz.text
            color: raiz.tinta
            font.weight: Font.DemiBold
            opacity: raiz.enabled ? 1 : 0.7
        }
        Item { Layout.fillWidth: true }
    }
}
