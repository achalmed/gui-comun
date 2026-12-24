// DatoCampo (4.7) — un par rótulo–valor de solo lectura para un panel lateral o una ficha: el rótulo tenue a la
// izquierda, con ancho fijo para que los valores de una columna empiecen en la misma vertical, y el valor a su lado,
// que baja de línea si no cabe. `Kirigami.FormLayout` centra su contenido aun con `wideMode: false` y es para
// formularios que se editan. Los hijos que se declaren van bajo el valor (una etiqueta de nivel, un enlace).
//     DatoCampo { rotulo: "Editorial"; valor: libro.editorial }
//     DatoCampo { rotulo: "Estado"; EtiquetaNivel { text: "verificada"; nivel: "positivo" } }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

RowLayout {
    id: raiz
    property string rotulo: ""
    property string valor: ""
    // lo que se lee cuando no hay valor ni hijos («—»); vacío: nada
    property string vacio: ""
    property real anchoRotulo: Kirigami.Units.gridUnit * 6
    default property alias contenido: valores.data
    readonly property string valorVisible: valor !== "" ? valor : vacio

    Layout.fillWidth: true
    spacing: Diseno.separacion
    Accessible.role: Accessible.Grouping
    Accessible.name: rotulo + (valorVisible !== "" ? ": " + valorVisible : "")

    EtiquetaCampo {
        text: raiz.rotulo
        elide: Text.ElideRight
        Layout.preferredWidth: raiz.anchoRotulo
        Layout.maximumWidth: raiz.anchoRotulo
    }
    ColumnLayout {
        id: valores
        Layout.fillWidth: true
        Layout.alignment: Qt.AlignTop
        spacing: Diseno.fino
        QQC2.Label {
            objectName: "valorCampo"
            visible: raiz.valorVisible !== ""
            text: raiz.valorVisible
            color: raiz.valor !== "" ? Kirigami.Theme.textColor : Diseno.textoTenue
            wrapMode: Text.Wrap
            Layout.fillWidth: true
        }
    }
}
