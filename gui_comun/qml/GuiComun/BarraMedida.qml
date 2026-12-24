// BarraMedida (4.6) — cuánto de un todo, en una barra fina: el espacio de un disco, el avance de una lectura, la parte
// de una categoría. Cabe en una celda de tabla o al lado de un texto. No es el progreso de una tarea (eso es la
// ProgressBar de la barra de estado): es una cantidad que se mira. Con `aviso` y `critico` cambia sola de nivel.
//     BarraMedida { valor: 0.91; aviso: 0.8; critico: 0.9; texto: "91 %" }       // en rojo: pasó el crítico
//     BarraMedida { valor: 0.4; nivel: "positivo" }
// 4.7: `color` (el de una categoría o un segmento: manda sobre el nivel), `marca` (un umbral dibujado sobre la barra:
// la edad de un sello que avisa a 0,6 y vence a 1) y cifras de ancho fijo, con `anchoTexto` para alinear una columna.
//     BarraMedida { valor: 0.32; color: categoria.color; texto: "3,2 GB"; anchoTexto: Kirigami.Units.gridUnit * 4 }
//     BarraMedida { valor: 0.7; marca: 0.6; aviso: 0.6; critico: 1 }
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
    // 4.7: un color propio (un dato: el de una categoría); transparente = el del nivel
    property color color: "transparent"
    // 4.7: un umbral dibujado, de 0 a 1; fuera de ese rango no hay marca
    property real marca: -1
    // 4.7: el ancho reservado al texto (0 = el suyo): las barras de una lista acaban en la misma columna
    property real anchoTexto: 0
    readonly property bool conMarca: marca >= 0 && marca <= 1
    readonly property color tono: color.a > 0 ? color : Diseno.colorNivel(nivelEfectivo)
    readonly property real fraccion: Math.max(0, Math.min(1, valor))
    readonly property string nivelEfectivo: nivel !== "" ? nivel : Diseno.nivelDeMedida(fraccion, aviso, critico)

    spacing: Diseno.ajustado
    Accessible.role: Accessible.ProgressBar
    Accessible.name: (descripcion !== "" ? descripcion + ": " : "") + (texto !== "" ? texto : Math.round(fraccion * 100) + " %")
                     + (conMarca ? ", umbral en " + Math.round(marca * 100) + " %" : "")

    Rectangle {
        id: carril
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
            color: raiz.tono
            Behavior on width { NumberAnimation { duration: Diseno.medio; easing.type: Diseno.curva } }
        }
        Rectangle {      // 4.7: la marca del umbral, un trazo que sobresale de la barra
            objectName: "marcaMedida"
            visible: raiz.conMarca
            x: Math.round(Math.max(0, Math.min(carril.width - width, carril.width * raiz.marca - width / 2)))
            anchors.verticalCenter: parent.verticalCenter
            width: Diseno.trazoGrueso
            height: carril.height + Diseno.ajustado
            radius: width / 2
            color: Kirigami.Theme.textColor
        }
    }
    QQC2.Label {
        visible: raiz.texto !== ""
        text: raiz.texto
        font.pointSize: Kirigami.Theme.smallFont.pointSize
        font.features: { "tnum": 1 }          // 4.7: cifras del mismo ancho, no bailan al cambiar
        color: Kirigami.Theme.disabledTextColor
        horizontalAlignment: Text.AlignRight
        elide: Text.ElideLeft
        Layout.preferredWidth: raiz.anchoTexto > 0 ? raiz.anchoTexto : implicitWidth
    }
}
