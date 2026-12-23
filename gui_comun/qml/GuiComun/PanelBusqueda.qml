// PanelBusqueda (4.5) — buscar en todos los archivos del proyecto: el texto, sus opciones y los resultados agrupados por
// archivo, con lo hallado en negrita; un clic lleva a la línea (`elegido`). «Reemplazar en todos» lo pide el studio
// (`reemplazarPedido`): abre los archivos y cambia ahí, sin guardar. `controlador`: gui_comun.busqueda.BusquedaArchivos;
// `abiertos()` da el texto sin guardar de los editores ({ruta: texto}).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: raiz

    property var controlador: null
    property var abiertos: () => ({})
    signal elegido(string ruta, int linea, int desde, int hasta)
    signal reemplazarPedido(var rutas, string opciones)

    spacing: 0
    function escapar(t) { return t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") }
    function abrir(texto) {
        if (texto) campo.text = texto
        campo.forceActiveFocus(); campo.selectAll()
        if (texto) buscar()
    }
    function buscar() { if (controlador) controlador.buscar(campo.text, regex.checked, mayusculas.checked, palabra.checked, abiertos()) }

    RowLayout {
        Layout.fillWidth: true
        Layout.margins: Kirigami.Units.smallSpacing
        spacing: Kirigami.Units.smallSpacing
        QQC2.TextField {
            id: campo
            Layout.fillWidth: true
            placeholderText: "Buscar en todos los archivos (Intro)"
            Accessible.name: "Buscar en todos los archivos"
            onAccepted: raiz.buscar()
        }
        QQC2.ToolButton { id: regex; checkable: true; text: ".*"; Accessible.name: "Expresión regular"; QQC2.ToolTip.text: Accessible.name; QQC2.ToolTip.visible: hovered; onToggled: raiz.buscar() }
        QQC2.ToolButton { id: mayusculas; checkable: true; text: "Aa"; Accessible.name: "Distinguir mayúsculas"; QQC2.ToolTip.text: Accessible.name; QQC2.ToolTip.visible: hovered; onToggled: raiz.buscar() }
        QQC2.ToolButton { id: palabra; checkable: true; text: "\\b"; Accessible.name: "Palabra entera"; QQC2.ToolTip.text: Accessible.name; QQC2.ToolTip.visible: hovered; onToggled: raiz.buscar() }
        QQC2.TextField {
            id: reemplazo
            Layout.fillWidth: true
            placeholderText: "Reemplazar por"
            Accessible.name: "Reemplazar por"
        }
        QQC2.Button {
            text: "Reemplazar en todos"
            icon.name: "edit-find-replace"
            enabled: raiz.controlador !== null && raiz.controlador.total > 0
            QQC2.ToolTip.text: "Abre los archivos y cambia el texto ahí, sin guardar: lo revisas, lo deshaces o lo guardas"
            QQC2.ToolTip.visible: hovered
            QQC2.ToolTip.delay: Kirigami.Units.toolTipDelay
            onClicked: raiz.reemplazarPedido(raiz.controlador.rutas, JSON.stringify({ patron: campo.text, reemplazo: reemplazo.text, regex: regex.checked,
                                                                                      mayusculas: mayusculas.checked, palabra: palabra.checked }))
        }
        QQC2.Label {
            text: raiz.controlador ? raiz.controlador.error || raiz.controlador.resumen : ""
            color: raiz.controlador && raiz.controlador.error ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.disabledTextColor
            font: Kirigami.Theme.smallFont
        }
    }
    Kirigami.Separator { Layout.fillWidth: true }
    ListView {
        id: lista
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        model: raiz.controlador ? raiz.controlador.modelo : null
        keyNavigationEnabled: true
        Accessible.name: "Resultados de la búsqueda"
        QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
        section.property: "archivo"
        section.delegate: Kirigami.ListSectionHeader { required property string section; width: lista.width; text: section }
        function elegir(i) { const f = raiz.controlador.fila(i); if (f.ruta) raiz.elegido(f.ruta, f.linea, f.desde, f.hasta) }
        Keys.onReturnPressed: elegir(currentIndex)
        delegate: QQC2.ItemDelegate {
            id: fila
            required property var model
            required property int index
            width: lista.width
            highlighted: ListView.isCurrentItem
            background: FondoSeleccion { elegida: fila.highlighted; sobre: fila.hovered; pulsada: fila.pressed; foco: fila.visualFocus; redondeada: false }
            Accessible.name: "Línea " + model.linea + ": " + model.antes + model.hallado + model.despues
            onClicked: { lista.currentIndex = index; lista.elegir(index) }
            contentItem: RowLayout {
                spacing: Kirigami.Units.largeSpacing
                QQC2.Label { text: fila.model.linea; color: Kirigami.Theme.disabledTextColor; horizontalAlignment: Text.AlignRight; Layout.preferredWidth: Kirigami.Units.gridUnit * 2.5; font: Kirigami.Theme.fixedWidthFont }
                QQC2.Label {
                    Layout.fillWidth: true
                    text: raiz.escapar(fila.model.antes) + "<b>" + raiz.escapar(fila.model.hallado) + "</b>" + raiz.escapar(fila.model.despues)
                    textFormat: Text.StyledText
                    elide: Text.ElideRight
                    font: Kirigami.Theme.fixedWidthFont
                }
            }
        }
        Kirigami.PlaceholderMessage {
            anchors.centerIn: parent
            visible: lista.count === 0
            text: raiz.controlador && raiz.controlador.resumen ? raiz.controlador.resumen : "Busca en todos los archivos a la vez"
        }
    }
}
