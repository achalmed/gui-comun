// DialogoTexto (4.5) — pide un dato corto (un nombre nuevo, un ancho) con sus sugerencias y llama a `alAceptar(texto)`.
//     dialogo.pedir({ titulo: "Cambiar el entorno", etiqueta: "Nombre", valor: "figure", sugerencias: ["table"],
//                     explicacion: "…", aceptar: "Cambiar" }, texto => …)
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.Dialog {
    id: dialogo

    property var datos: ({})
    property var alAceptar: null
    showCloseButton: false
    title: datos.titulo || ""
    padding: Kirigami.Units.largeSpacing
    preferredWidth: Kirigami.Units.gridUnit * 24
    standardButtons: Kirigami.Dialog.Cancel
    customFooterActions: [Kirigami.Action { text: dialogo.datos.aceptar || "Aceptar"; icon.name: "dialog-ok-apply"; enabled: campo.editText.trim() !== ""; onTriggered: dialogo.aceptar() }]

    function pedir(d, f) {
        datos = d
        alAceptar = f
        campo.model = d.sugerencias || []
        campo.currentIndex = -1
        campo.editText = d.valor || ""
        open()
        Qt.callLater(() => { campo.contentItem.forceActiveFocus(); campo.contentItem.selectAll() })
    }
    function aceptar() {
        const t = campo.editText.trim(), f = alAceptar
        if (t === "") return
        close()
        if (f) f(t)
    }
    ColumnLayout {
        spacing: Kirigami.Units.smallSpacing
        QQC2.Label { visible: text !== ""; text: dialogo.datos.explicacion || ""; wrapMode: Text.WordWrap; Layout.fillWidth: true; color: Kirigami.Theme.disabledTextColor }
        QQC2.Label { visible: text !== ""; text: dialogo.datos.etiqueta || "" }
        QQC2.ComboBox { id: campo; editable: true; Layout.fillWidth: true; Accessible.name: dialogo.datos.etiqueta || dialogo.title; onAccepted: dialogo.aceptar() }
    }
}
