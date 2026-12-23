// DialogoAnalisis (4.5) — el análisis de un texto (gui_comun.estadistica): sus cuentas, las palabras y las frases que más
// se repiten, las repeticiones cercanas («de de», la misma palabra dos veces en tres líneas) y las oraciones más largas.
// Un clic en una repetición lleva a ella (`irA(inicio, fin)`). Solo cuenta: no cambia nada.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.Dialog {
    id: dialogo

    property var r: ({})
    property string alcance: ""
    property string vista: "palabras"
    signal irA(int inicio, int fin)
    showCloseButton: false
    title: "Análisis del texto" + (alcance ? " · " + alcance : "")
    standardButtons: Kirigami.Dialog.Close
    preferredWidth: Kirigami.Units.gridUnit * 36
    preferredHeight: Kirigami.Units.gridUnit * 32
    padding: Kirigami.Units.largeSpacing

    function mostrar(resultado, de) { r = resultado; alcance = de || ""; vista = (resultado.repeticiones || []).some(x => x.doble) ? "repeticiones" : "palabras"; open() }
    function n(v) { return (v || 0).toLocaleString(Qt.locale("es_PE"), "f", 0) }
    readonly property var filas: vista === "palabras" ? (r.frecuentes || []).map(x => ({ a: x.palabra, b: x.veces + (x.veces === 1 ? " vez" : " veces"), c: x.porcentaje + " %" }))
                               : vista === "frases" ? (r.frases || []).map(x => ({ a: x.frase, b: x.veces + (x.veces === 1 ? " vez" : " veces"), c: "" }))
                               : vista === "largas" ? (r.largas || []).map(x => ({ a: x.texto, b: x.palabras + " palabras", c: "" }))
                               : (r.repeticiones || []).map(x => ({ a: x.palabra, b: x.doble ? "seguida: «" + x.palabra + " " + x.palabra + "»" : "a " + x.a + " palabras", c: "línea " + x.linea, i: x.inicio, f: x.fin }))

    ColumnLayout {
        spacing: Kirigami.Units.largeSpacing
        GridLayout {
            Layout.fillWidth: true
            columns: 4
            rowSpacing: Kirigami.Units.smallSpacing
            columnSpacing: Kirigami.Units.largeSpacing * 2
            Repeater {
                model: [["Palabras", dialogo.n(dialogo.r.palabras)], ["Distintas", dialogo.n(dialogo.r.distintas) + " (" + (dialogo.r.densidad || 0) + " %)"],
                        ["Oraciones", dialogo.n(dialogo.r.oraciones)], ["Palabras por oración", String(dialogo.r.por_oracion || 0).replace(".", ",")],
                        ["Párrafos", dialogo.n(dialogo.r.parrafos)], ["Caracteres", dialogo.n(dialogo.r.caracteres_sin_espacios)],
                        ["Lectura", (dialogo.r.minutos || 0) + " min"], ["Repeticiones cercanas", dialogo.n((dialogo.r.repeticiones || []).length)]]
                delegate: ColumnLayout {
                    required property var modelData
                    spacing: 0
                    QQC2.Label { text: modelData[1]; font.weight: Font.DemiBold; font.pointSize: Kirigami.Theme.defaultFont.pointSize * 1.2 }
                    QQC2.Label { text: modelData[0]; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
                }
            }
        }
        SelectorSegmentado {
            Layout.alignment: Qt.AlignHCenter
            titulo: "Qué se ve"
            compacto: true
            opciones: [{ clave: "palabras", texto: "Palabras" }, { clave: "frases", texto: "Frases" }, { clave: "repeticiones", texto: "Repeticiones" }, { clave: "largas", texto: "Oraciones largas" }]
            actual: dialogo.vista
            onElegida: clave => dialogo.vista = clave
        }
        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredHeight: Kirigami.Units.gridUnit * 18
            clip: true
            model: dialogo.filas
            Accessible.name: "Resultado del análisis"
            QQC2.ScrollBar.vertical: QQC2.ScrollBar {}
            delegate: QQC2.ItemDelegate {
                required property var modelData
                width: lista.width
                hoverEnabled: modelData.i !== undefined
                Accessible.name: modelData.a + ", " + modelData.b + " " + modelData.c
                onClicked: if (modelData.i !== undefined) { dialogo.close(); dialogo.irA(modelData.i, modelData.f) }
                contentItem: RowLayout {
                    spacing: Kirigami.Units.largeSpacing
                    QQC2.Label { Layout.fillWidth: true; text: modelData.a; textFormat: Text.PlainText; wrapMode: dialogo.vista === "largas" ? Text.WordWrap : Text.NoWrap; elide: Text.ElideRight; maximumLineCount: 4 }
                    QQC2.Label { text: modelData.b; color: Kirigami.Theme.disabledTextColor }
                    QQC2.Label { visible: text !== ""; text: modelData.c; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
                }
            }
            Kirigami.PlaceholderMessage { anchors.centerIn: parent; visible: lista.count === 0; text: "Nada que mostrar aquí" }
        }
    }
}
