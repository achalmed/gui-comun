// AnilloProgreso (4.6) — una proporción en un anillo, con su cifra en el centro: el avance de un libro, la parte ocupada
// de un disco, lo cubierto de una meta. Uno por vista (es lo que más pesa a la vista); para varias cantidades en lista,
// BarraMedida. Con `aviso` y `critico` cambia solo de nivel.
//     AnilloProgreso { valor: 0.62; rotulo: "leído" }          // 62 % en el centro
//     AnilloProgreso { valor: 0.91; aviso: 0.8; critico: 0.9; texto: "22 GB"; rotulo: "libres" }
import QtQuick
import QtQuick.Shapes
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

Item {
    id: raiz
    // de 0 a 1
    property real valor: 0
    property string nivel: ""
    property real aviso: 2
    property real critico: 2
    // lo que se lee en el centro; por omisión, el porcentaje
    property string texto: ""
    property string rotulo: ""
    property real grosor: Math.max(4, Kirigami.Units.smallSpacing * 1.5)
    property real lado: Kirigami.Units.gridUnit * 6
    readonly property real fraccion: Math.max(0, Math.min(1, valor))
    readonly property string nivelEfectivo: nivel !== "" ? nivel : Diseno.nivelDeMedida(fraccion, aviso, critico)
    readonly property string textoCentro: texto !== "" ? texto : Math.round(fraccion * 100) + " %"
    // lo que se dibuja sigue al valor con una transición (0 si el usuario apagó las animaciones)
    property real dibujado: fraccion
    Behavior on dibujado { NumberAnimation { duration: Diseno.largo; easing.type: Diseno.curva } }

    implicitWidth: lado
    implicitHeight: lado
    Accessible.role: Accessible.ProgressBar
    Accessible.name: textoCentro + (rotulo !== "" ? " " + rotulo : "")

    Shape {
        id: forma
        anchors.centerIn: parent
        width: Math.min(raiz.width, raiz.height); height: width
        preferredRendererType: Shape.CurveRenderer
        readonly property real r: (width - raiz.grosor) / 2
        ShapePath {      // el carril
            strokeColor: Diseno.capa(0.1); strokeWidth: raiz.grosor; fillColor: "transparent"; capStyle: ShapePath.FlatCap
            PathAngleArc { centerX: forma.width / 2; centerY: forma.height / 2; radiusX: forma.r; radiusY: forma.r; startAngle: 0; sweepAngle: 360 }
        }
        ShapePath {      // lo cubierto, desde arriba y en el sentido del reloj
            strokeColor: raiz.dibujado > 0 ? Diseno.colorNivel(raiz.nivelEfectivo) : "transparent"
            strokeWidth: raiz.grosor; fillColor: "transparent"; capStyle: ShapePath.RoundCap
            PathAngleArc { centerX: forma.width / 2; centerY: forma.height / 2; radiusX: forma.r; radiusY: forma.r; startAngle: -90; sweepAngle: 360 * raiz.dibujado }
        }
    }
    Column {
        anchors.centerIn: parent
        width: forma.width - raiz.grosor * 4
        QQC2.Label {
            width: parent.width
            text: raiz.textoCentro
            horizontalAlignment: Text.AlignHCenter
            font.pointSize: Diseno.puntosTitular
            font.weight: Font.DemiBold
            fontSizeMode: Text.HorizontalFit
            minimumPointSize: Kirigami.Theme.smallFont.pointSize
        }
        QQC2.Label {
            width: parent.width
            visible: raiz.rotulo !== ""
            text: raiz.rotulo
            horizontalAlignment: Text.AlignHCenter
            font: Kirigami.Theme.smallFont
            color: Kirigami.Theme.disabledTextColor
            elide: Text.ElideRight
        }
    }
}
