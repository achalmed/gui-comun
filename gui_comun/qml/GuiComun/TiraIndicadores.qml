// TiraIndicadores (4.6) — las cifras de una página en una sola tira, separadas por una línea fina: la cabecera de un
// informe, no una fila de tarjetas. Reparte el ancho por igual y, si no caben, baja a más renglones (nunca recorta una
// cifra). Es lo que en un panel web serían las «tarjetas KPI», llevado a la densidad de un programa de escritorio.
//     TiraIndicadores { indicadores: [{clave: "libros", valor: "1 284", rotulo: "Libros", detalle: "+12 este mes",
//                       nivel: "positivo", tendencia: [3, 4, 6], interactiva: true}]; onPulsado: clave => ir(clave) }
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

GridLayout {
    id: raiz
    // [{clave, valor, rotulo, detalle?, nivel?, tendencia?, icono?, interactiva?, ayuda?}]
    property var indicadores: []
    // el ancho mínimo de una cifra antes de bajar de renglón
    property real anchoMinimo: Kirigami.Units.gridUnit * 11
    signal pulsado(string clave)

    readonly property int cuantos: indicadores ? indicadores.length : 0
    columns: Math.max(1, Math.min(cuantos, Math.floor(width / anchoMinimo)))
    columnSpacing: 0
    rowSpacing: Diseno.separacion
    Accessible.role: Accessible.Grouping
    Accessible.name: "Indicadores"

    Repeater {
        model: raiz.indicadores
        delegate: RowLayout {
            id: celda
            required property var modelData
            required property int index
            spacing: 0
            Layout.fillWidth: true
            Layout.preferredWidth: 1          // todas igual de anchas
            Kirigami.Separator {
                visible: celda.index % raiz.columns !== 0
                Layout.fillHeight: true
                Layout.topMargin: Diseno.ajustado
                Layout.bottomMargin: Diseno.ajustado
                Layout.rightMargin: Diseno.separacion
            }
            Indicador {
                Layout.fillWidth: true
                valor: celda.modelData.valor ?? ""
                rotulo: celda.modelData.rotulo ?? ""
                detalle: celda.modelData.detalle ?? ""
                nivel: celda.modelData.nivel ?? ""
                tendencia: celda.modelData.tendencia ?? []
                icono: celda.modelData.icono ?? ""
                interactiva: celda.modelData.interactiva ?? false
                ayuda: celda.modelData.ayuda ?? ""
                onPulsada: raiz.pulsado(celda.modelData.clave ?? "")
            }
        }
    }
}
