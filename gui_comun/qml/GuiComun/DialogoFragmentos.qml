// DialogoFragmentos (4.5) — los fragmentos del usuario (gui_comun.fragmentos): a la izquierda, la lista (los tuyos y los
// que trae el studio); a la derecha, el elegido con su nombre, su disparador (se escribe y Tab lo expande) y su texto.
// Los del studio no se cambian: «Duplicar» hace uno tuyo. «Insertar» lo escribe en el cursor (`insertar(texto)`).
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.Dialog {
    id: dialogo

    property var controlador: null
    property bool puedeInsertar: true
    property int fila: -1                             // en `controlador.lista`; −1: uno nuevo
    property string error: ""
    readonly property var lista: controlador ? controlador.lista : []
    readonly property var actual: fila >= 0 && fila < lista.length ? lista[fila] : null
    readonly property bool propio: actual === null || actual.propio
    signal insertar(string texto)
    showCloseButton: false
    title: "Fragmentos"
    preferredWidth: Kirigami.Units.gridUnit * 44
    preferredHeight: Kirigami.Units.gridUnit * 28
    padding: Kirigami.Units.largeSpacing
    standardButtons: Kirigami.Dialog.Close
    customFooterActions: [
        Kirigami.Action { text: "Nuevo"; icon.name: "list-add"; onTriggered: { dialogo.elegir(-1); nombre.forceActiveFocus() } },
        Kirigami.Action { text: "Duplicar"; icon.name: "edit-copy"; visible: dialogo.actual !== null; onTriggered: { const x = dialogo.actual; dialogo.elegir(-1); nombre.text = x.nombre + " (copia)"; texto.text = x.texto } },
        Kirigami.Action { text: "Quitar"; icon.name: "edit-delete"; visible: dialogo.actual !== null && dialogo.propio; onTriggered: { dialogo.controlador.quitar(dialogo.actual.indice); dialogo.elegir(-1) } },
        Kirigami.Action { text: "Guardar"; icon.name: "document-save"; visible: dialogo.propio; onTriggered: dialogo.guardar() },
        Kirigami.Action { text: "Insertar"; icon.name: "insert-text"; enabled: dialogo.puedeInsertar && texto.text !== ""; onTriggered: { const t = texto.text; dialogo.close(); dialogo.insertar(t) } }
    ]

    function abrir() { elegir(lista.length ? 0 : -1); open() }
    function abrirNuevo(contenido) { elegir(-1); texto.text = contenido || ""; open(); Qt.callLater(() => nombre.forceActiveFocus()) }
    function elegir(i) {
        fila = i
        error = ""
        nombre.text = actual ? actual.nombre : ""
        disparador.text = actual ? actual.disparador : ""
        texto.text = actual ? actual.texto : ""
    }
    function guardar() {
        const nuevo = actual === null, d = { nombre: nombre.text, disparador: disparador.text, texto: texto.text }
        error = controlador.guardar(nuevo ? -1 : actual.indice, d)
        if (error === "" && nuevo) elegir(lista.filter(x => x.propio).length - 1)
    }

    RowLayout {
        spacing: Kirigami.Units.largeSpacing
        QQC2.ScrollView {
            Layout.preferredWidth: Kirigami.Units.gridUnit * 16
            Layout.fillHeight: true
            ListView {
                id: vista
                clip: true
                model: dialogo.lista
                Accessible.name: "Fragmentos"
                delegate: QQC2.ItemDelegate {
                    id: item
                    required property var modelData
                    required property int index
                    width: vista.width
                    highlighted: index === dialogo.fila
                    background: FondoSeleccion { elegida: item.highlighted; sobre: item.hovered; pulsada: item.pressed; foco: item.visualFocus }
                    Accessible.name: modelData.nombre + (modelData.disparador ? ", disparador " + modelData.disparador : "")
                    onClicked: dialogo.elegir(index)
                    contentItem: RowLayout {
                        QQC2.Label { Layout.fillWidth: true; text: item.modelData.nombre; elide: Text.ElideRight; font.weight: item.modelData.propio ? Font.DemiBold : Font.Normal }
                        QQC2.Label { text: item.modelData.disparador; font: Kirigami.Theme.fixedWidthFont; color: Kirigami.Theme.disabledTextColor }
                    }
                }
            }
        }
        ColumnLayout {
            spacing: Kirigami.Units.smallSpacing
            QQC2.Label { text: "Nombre" }
            QQC2.TextField { id: nombre; Layout.fillWidth: true; readOnly: !dialogo.propio; Accessible.name: "Nombre" }
            QQC2.Label { text: "Disparador (se escribe y Tab lo expande)" }
            QQC2.TextField { id: disparador; Layout.fillWidth: true; readOnly: !dialogo.propio; font.family: Kirigami.Theme.fixedWidthFont.family; Accessible.name: "Disparador" }
            QQC2.Label { text: "Texto: %| es el cursor; %s, lo elegido; %% un «%»" }
            QQC2.ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                QQC2.TextArea {
                    id: texto
                    readOnly: !dialogo.propio
                    Kirigami.SpellCheck.enabled: false
                    textFormat: TextEdit.PlainText
                    wrapMode: TextEdit.NoWrap
                    font.family: Kirigami.Theme.fixedWidthFont.family
                    Accessible.name: "Texto del fragmento"
                }
            }
            QQC2.Label { visible: text !== ""; text: dialogo.error; color: Kirigami.Theme.negativeTextColor; Layout.fillWidth: true; wrapMode: Text.WordWrap }
            QQC2.Label { visible: !dialogo.propio; text: "Lo trae el studio: «Duplicar» hace uno tuyo."; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
        }
    }
}
