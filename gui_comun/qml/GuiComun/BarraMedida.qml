// BarraMedida (4.6) — cuánto de un todo, en una barra fina: el espacio de un disco, el avance de una lectura, la parte
// de una categoría. Cabe en una celda de tabla o al lado de un texto. No es el progreso de una tarea (eso es la
// ProgressBar de la barra de estado): es una cantidad que se mira. Con `aviso` y `critico` cambia sola de nivel.
//     BarraMedida { valor: 0.91; aviso: 0.8; critico: 0.9; texto: "91 %" }       // en rojo: pasó el crítico
//     BarraMedida { valor: 0.4; nivel: "positivo" }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

RowLayout {
    id: raiz
    // de 0 a 1
    property real valor: 0
    // "" = se decide con `aviso` y `critico` (sin ellos, el acento); o un nivel fijo
    property string nivel: ""
    property real aviso: 2
    property real critico: 2
    property string texto: ""
    property string descripcion: ""
    readonly property real fraccion: Math.max(0, Math.min(1, valor))
    readonly property string nivelEfectivo: nivel !== "" ? nivel : Diseno.nivelDeMedida(fraccion, aviso, critico)

    spacing: Diseno.ajustado
    Accessible.role: Accessible.ProgressBar
    Accessible.name: (descripcion !== "" ? descripcion + ": " : "") + (texto !== "" ? texto : Math.round(fraccion * 100) + " %")

    Rectangle {
        Layout.fillWidth: true
        Layout.minimumWidth: Kirigami.Units.gridUnit * 3
        Layout.preferredWidth: Kirigami.Units.gridUnit * 8
        Layout.alignment: Qt.AlignVCenter
        implicitHeight: Math.max(4, Kirigami.Units.smallSpacing)
        radius: height / 2
        color: Diseno.capa(0.1)
        Rectangle {
            height: parent.height
            radius: parent.radius
            width: raiz.fraccion > 0 ? Math.max(height, parent.width * raiz.fraccion) : 0
            color: Diseno.colorNivel(raiz.nivelEfectivo)
            Behavior on width { NumberAnimation { duration: Diseno.medio; easing.type: Diseno.curva } }
        }
    }
    QQC2.Label {
        visible: raiz.texto !== ""
        text: raiz.texto
        font: Kirigami.Theme.smallFont
        color: Kirigami.Theme.disabledTextColor
        horizontalAlignment: Text.AlignRight
    }
}
