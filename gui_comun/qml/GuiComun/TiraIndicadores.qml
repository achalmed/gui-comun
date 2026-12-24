// TiraIndicadores (4.6) — las cifras de una página en una sola tira, separadas por una línea fina: la cabecera de un
// informe, no una fila de tarjetas. Reparte el ancho por igual y, si no caben, baja a más renglones (nunca recorta una
// cifra). Es lo que en un panel web serían las «tarjetas KPI», llevado a la densidad de un programa de escritorio.
//     TiraIndicadores { indicadores: [{clave: "libros", valor: "1 284", rotulo: "Libros", detalle: "+12 este mes",
//                       nivel: "positivo", tendencia: [3, 4, 6], interactiva: true}]; onPulsado: clave => ir(clave) }
// 4.7: es un GridLayout y dentro de un ColumnLayout pedía todo el alto: ahora no crece a lo alto
// (`Layout.fillHeight: false`; quien lo quiera lo pone). Las columnas son iguales de verdad y el detalle que no cabe
// se corta con puntos. Forma estrecha: cuando no caben todas en un renglón, `alEstrechar: "prioridad"` deja las que
// caben (las de `prioridad` más baja primero; sin prioridad, las primeras) y usa su `detalleCorto`; por omisión
// (`"renglones"`) baja a más renglones, como en 4.6. `elegida` en una cifra la marca como filtro puesto.
import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import GuiComun.Diseno

GridLayout {
    id: raiz
    // [{clave, valor, rotulo, detalle?, nivel?, tendencia?, icono?, interactiva?, ayuda?,
    //   4.7: detalleCorto?, prioridad?, elegida?, alternable?}]
    property var indicadores: []
    // 4.7: qué hace cuando no caben en un renglón: "renglones" (baja a más renglones) o "prioridad" (se quedan las que
    // caben, por `prioridad` ascendente, con su `detalleCorto`)
    property string alEstrechar: "renglones"
    // el ancho mínimo de una cifra antes de bajar de renglón
    property real anchoMinimo: Kirigami.Units.gridUnit * 11
    signal pulsado(string clave)

    readonly property int cuantos: indicadores ? indicadores.length : 0
    readonly property int caben: Math.max(1, Math.floor(width / anchoMinimo))
    readonly property bool estrecha: cuantos > caben
    // las cifras que se ven: todas, o en la forma estrecha por prioridad las `caben` más importantes, en su orden
    readonly property var visibles: {
        const todas = indicadores || []
        if (alEstrechar !== "prioridad" || !estrecha) return todas
        const orden = todas.map((d, i) => ({ i: i, p: d.prioridad !== undefined ? d.prioridad : i }))
        orden.sort((a, b) => a.p - b.p || a.i - b.i)
        const quedan = orden.slice(0, caben).map(o => o.i)
        return todas.filter((d, i) => quedan.indexOf(i) >= 0)
    }
    readonly property var ocultas: (indicadores || []).filter(d => visibles.indexOf(d) < 0).map(d => d.clave ?? "")
    columns: Math.max(1, Math.min(visibles.length, caben))
    Layout.fillHeight: false
    columnSpacing: 0
    uniformCellWidths: true             // 4.7: columnas iguales aunque un detalle sea largo
    rowSpacing: Diseno.separacion
    Accessible.role: Accessible.Grouping
    Accessible.name: "Indicadores"

    Repeater {
        model: raiz.visibles
        delegate: RowLayout {
            id: celda
            required property var modelData
            required property int index
            spacing: 0
            Layout.fillWidth: true
            Layout.preferredWidth: 1          // todas igual de anchas
            Layout.minimumWidth: 0            // 4.7: ni un detalle largo ensancha su columna: se corta con puntos
            Layout.alignment: Qt.AlignTop
            Kirigami.Separator {
                visible: celda.index % raiz.columns !== 0
                Layout.fillHeight: true
                Layout.topMargin: Diseno.ajustado
                Layout.bottomMargin: Diseno.ajustado
                Layout.rightMargin: Diseno.separacion
            }
            Indicador {
                Layout.fillWidth: true
                Layout.minimumWidth: 0
                detalleCorto: celda.modelData.detalleCorto ?? ""
                estrecha: raiz.estrecha
                elegida: celda.modelData.elegida ?? false
                alternable: celda.modelData.alternable ?? false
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
