// PanelSimbolos (4.5) — los símbolos matemáticos de LaTeX en una rejilla, con su glifo, por categorías y con búsqueda en
// español («pertenece», «suma»); los favoritos y los más usados primero. Un clic pide escribirlo (`elegido(orden)`, una
// plantilla: `%|` es el cursor); el clic derecho lo pone o lo quita de los favoritos. `controlador`: gui_comun.simbolos.
//     PanelSimbolos { controlador: studio.simbolos; onElegido: orden => … }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: raiz

    property var controlador: null
    property string categoria: "Griegas"
    signal elegido(string orden)

    spacing: Kirigami.Units.smallSpacing
    function buscar() { rejilla.model = controlador ? controlador.buscar(filtro.text, filtro.text.trim() !== "" ? "" : categoria) : [] }
    onControladorChanged: buscar()
    onCategoriaChanged: buscar()
    Component.onCompleted: buscar()
    Connections { target: raiz.controlador; function onCambiado() { if (raiz.categoria === "Favoritos") raiz.buscar() } }

    Kirigami.SearchField {
        id: filtro
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.smallSpacing
        Layout.rightMargin: Kirigami.Units.smallSpacing
        placeholderText: "Buscar un símbolo"
        Accessible.name: "Buscar un símbolo por su nombre o su orden"
        onTextChanged: raiz.buscar()
        Keys.onReturnPressed: if (rejilla.model.length > 0) rejilla.elegir(rejilla.model[0])
    }
    QQC2.ComboBox {
        Layout.fillWidth: true
        Layout.leftMargin: Kirigami.Units.smallSpacing
        Layout.rightMargin: Kirigami.Units.smallSpacing
        enabled: filtro.text.trim() === ""
        model: raiz.controlador ? raiz.controlador.categorias.concat(["Usados", "Favoritos"]) : []
        currentIndex: Math.max(0, model.indexOf(raiz.categoria))
        Accessible.name: "Categoría de símbolos"
        onActivated: raiz.categoria = currentText
    }
    QQC2.ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        GridView {
            id: rejilla
            clip: true
            cellWidth: Math.max(Kirigami.Units.gridUnit * 2.6, Math.floor(width / Math.max(1, Math.floor(width / (Kirigami.Units.gridUnit * 2.6)))))
            cellHeight: Kirigami.Units.gridUnit * 2.4
            keyNavigationEnabled: true
            Accessible.name: "Símbolos"
            function elegir(s) { if (!s) return; raiz.controlador.anotarUso(s.orden); raiz.elegido(s.orden) }
            Keys.onReturnPressed: elegir(model[currentIndex])
            delegate: QQC2.ItemDelegate {
                id: celda
                required property var modelData
                required property int index
                width: rejilla.cellWidth
                height: rejilla.cellHeight
                padding: 0
                highlighted: false
                Accessible.name: (modelData.nombre || modelData.orden) + ", " + modelData.orden
                QQC2.ToolTip.text: modelData.orden.replace("%|", "") + (modelData.nombre ? "\n" + modelData.nombre : "") + "\nClic derecho: favorito"
                QQC2.ToolTip.visible: hovered
                QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
                contentItem: QQC2.Label {
                    text: celda.modelData.glifo
                    textFormat: Text.PlainText
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                    font.pointSize: Kirigami.Theme.defaultFont.pointSize * (text.length > 2 ? 0.95 : 1.4)
                    fontSizeMode: Text.HorizontalFit
                    minimumPointSize: 6
                }
                onClicked: rejilla.elegir(modelData)
                TapHandler { acceptedButtons: Qt.RightButton; onTapped: raiz.controlador.alternarFavorito(celda.modelData.orden) }
            }
            Kirigami.PlaceholderMessage {
                anchors.centerIn: parent
                width: parent.width - Kirigami.Units.gridUnit * 2
                visible: rejilla.count === 0
                text: raiz.categoria === "Favoritos" && filtro.text === "" ? "Sin favoritos: clic derecho en un símbolo"
                      : raiz.categoria === "Usados" && filtro.text === "" ? "Aquí irán los que más uses" : "Ningún símbolo con ese nombre"
            }
        }
    }
}
