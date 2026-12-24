// Indicador (4.6) — una cifra con su rótulo, y si los hay, su variación («+12 % esta semana», con el color de su nivel)
// y su tendencia (TrazoTendencia). Sin caja ni sombra: es texto alineado, no una tarjeta; varias van en una
// TiraIndicadores. Si `interactiva`, es un botón que lleva a donde esa cifra se explica (`pulsada`), con foco de teclado.
// Generaliza la `Cifra` de Biblioteca Studio.
//     Indicador { valor: "1 284"; rotulo: "Libros"; detalle: "+12 este mes"; nivel: "positivo"; tendencia: [3, 4, 6, 8] }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

QQC2.AbstractButton {
    id: raiz
    property string valor: ""
    property string rotulo: ""
    property string detalle: ""
    // el significado del detalle: «positivo», «negativo», «neutro»; "" = tenue
    property string nivel: ""
    property var tendencia: []
    property string icono: ""
    property bool interactiva: false
    property string ayuda: ""
    signal pulsada()

    hoverEnabled: interactiva
    focusPolicy: interactiva ? Qt.StrongFocus : Qt.NoFocus
    padding: Diseno.ajustado
    Accessible.role: interactiva ? Accessible.Button : Accessible.StaticText
    Accessible.name: rotulo + ": " + valor + (detalle !== "" ? ", " + detalle : "")
    Accessible.description: ayuda
    onClicked: if (interactiva) pulsada()
    Keys.onReturnPressed: if (interactiva) pulsada()

    contentItem: RowLayout {
        spacing: Diseno.separacion
        Kirigami.Icon {
            visible: raiz.icono !== ""
            source: raiz.icono
            Layout.alignment: Qt.AlignTop
            implicitWidth: Kirigami.Units.iconSizes.smallMedium
            implicitHeight: implicitWidth
            color: Kirigami.Theme.disabledTextColor
            isMask: true
        }
        ColumnLayout {
            spacing: 0
            Layout.fillWidth: true
            QQC2.Label {
                Layout.fillWidth: true
                text: raiz.valor
                font.pointSize: Diseno.puntosCifra
                font.weight: Font.DemiBold
                font.features: { "tnum": 1 }      // cifras del mismo ancho: no bailan al cambiar
                elide: Text.ElideRight
            }
            QQC2.Label {
                Layout.fillWidth: true
                text: raiz.rotulo
                font: Kirigami.Theme.smallFont
                color: Kirigami.Theme.disabledTextColor
                wrapMode: Text.WordWrap           // el rótulo dice qué es la cifra: baja a un segundo renglón antes que cortarse
                maximumLineCount: 2
                elide: Text.ElideRight
            }
            QQC2.Label {
                Layout.fillWidth: true
                visible: raiz.detalle !== ""
                text: raiz.detalle
                font: Kirigami.Theme.smallFont
                // en oscuro el color del nivel se aclara hacia el texto, como en EtiquetaNivel
                color: raiz.nivel === "" ? Kirigami.Theme.disabledTextColor
                     : Diseno.oscuro ? Kirigami.ColorUtils.linearInterpolation(Diseno.colorNivel(raiz.nivel), Kirigami.Theme.textColor, 0.3)
                     : Diseno.colorNivel(raiz.nivel)
                elide: Text.ElideRight
            }
        }
        TrazoTendencia {
            // la tendencia es lo primero que cede cuando falta ancho
            visible: raiz.tendencia.length > 1 && raiz.width >= Kirigami.Units.gridUnit * 11
            valores: raiz.tendencia
            nivel: raiz.nivel
            relleno: true
            Layout.alignment: Qt.AlignVCenter
        }
    }
    background: Rectangle {
        radius: Diseno.radio
        color: !raiz.interactiva ? "transparent"
             : raiz.down ? Diseno.capa(Diseno.alfaPulsado) : raiz.hovered ? Diseno.capa(Diseno.alfaSobre) : "transparent"
        border.width: raiz.visualFocus ? Diseno.trazoGrueso : 0
        border.color: Kirigami.Theme.focusColor
        Behavior on color { ColorAnimation { duration: Diseno.breve } }
    }
    QQC2.ToolTip.text: ayuda
    QQC2.ToolTip.visible: hovered && ayuda !== ""
    QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
}
