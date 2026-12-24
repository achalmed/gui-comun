// EtiquetaCampo (4.7) — el nombre de un dato en una ficha de solo lectura («Qué hace», «De dónde sale»): texto tenue
// alineado arriba, para la primera columna de un GridLayout. Para el par completo, DatoCampo; `PaginaFormulario` es
// para formularios que se editan. Nació en Huella Studio.
//     GridLayout { columns: 2; EtiquetaCampo { text: "Severidad" } QQC2.Label { text: hallazgo.severidad } }
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import GuiComun.Diseno

QQC2.Label {
    Layout.alignment: Qt.AlignLeft | Qt.AlignTop
    color: Diseno.textoTenue
}
