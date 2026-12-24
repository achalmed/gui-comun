// TrazoTendencia (4.6) — la tendencia de una cifra en una línea pequeña, sin ejes ni números: los últimos valores, con
// el último punto marcado. Acompaña a un Indicador o a una celda; la cifra va al lado, nunca dentro. Viene del
// minigráfico de Datafw («la chispa» de una variable), ahora con el color de un nivel y un relleno tenue opcional.
//     TrazoTendencia { valores: [3, 4, 4, 6, 5, 8]; nivel: "positivo"; relleno: true }
import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

Item {
    id: raiz
    property var valores: []
    // "" = el acento del tema; o un nivel («positivo», «neutro», «negativo»)
    property string nivel: ""
    property color tono: nivel === "" ? Kirigami.Theme.highlightColor : Diseno.colorNivel(nivel)
    property bool relleno: false
    property string descripcion: ""

    implicitWidth: Kirigami.Units.gridUnit * 4
    implicitHeight: Kirigami.Units.gridUnit * 1.2
    readonly property real lo: valores.length ? Math.min(...valores) : 0
    readonly property real hi: valores.length ? Math.max(...valores) : 1
    readonly property real margen: Kirigami.Units.smallSpacing
    function px(i) { return valores.length < 2 ? width / 2 : margen + i / (valores.length - 1) * (width - 2 * margen) }
    function py(v) { return hi === lo ? height / 2 : margen + (hi - v) / (hi - lo) * (height - 2 * margen) }
    readonly property var puntos: valores.map((v, i) => Qt.point(px(i), py(v)))

    Accessible.role: Accessible.Graphic
    Accessible.name: descripcion !== "" ? descripcion
        : valores.length > 1 ? "Tendencia: de " + valores[0] + " a " + valores[valores.length - 1] : "Sin tendencia"

    Shape {
        anchors.fill: parent
        visible: raiz.valores.length > 1
        preferredRendererType: Shape.CurveRenderer
        ShapePath {      // el relleno: la misma línea cerrada contra el pie
            strokeColor: "transparent"
            fillColor: raiz.relleno ? Qt.alpha(raiz.tono, 0.14) : "transparent"
            PathPolyline {
                path: raiz.puntos.length > 1
                      ? [Qt.point(raiz.px(0), raiz.height)].concat(raiz.puntos, [Qt.point(raiz.px(raiz.valores.length - 1), raiz.height)])
                      : []
            }
        }
        ShapePath {
            strokeColor: raiz.tono; strokeWidth: 1.5; fillColor: "transparent"; joinStyle: ShapePath.RoundJoin
            PathPolyline { path: raiz.puntos }
        }
    }
    Rectangle {
        visible: raiz.valores.length > 0
        width: Kirigami.Units.smallSpacing * 1.5; height: width; radius: width / 2; color: raiz.tono
        x: raiz.px(raiz.valores.length - 1) - width / 2
        y: raiz.py(raiz.valores[raiz.valores.length - 1] || 0) - height / 2
    }
}
