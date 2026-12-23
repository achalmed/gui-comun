// EditorTexto (3.1) — un archivo abierto en un editor: TextArea con resaltado de KSyntaxHighlighting (el tema claro u
// oscuro según el fondo de Kirigami), números de línea (solo las visibles), ir a línea, comentar la selección con el
// comentario del lenguaje (Ctrl+T en LaTeX), autocompletado opcional (`completar`, una función que da el studio) y
// Ctrl+clic (`ctrlClic`: SyncTeX en LaTeX). Cada archivo tiene su TextArea y con él su historial de deshacer. Nunca
// escribe en disco: `guardar()` lo pide el studio con su acción (Ctrl+S) a `controlador` (gui_comun.editor). Viene de
// LaTeX Studio y Quarto Studio (que lo copió); «modificado» compara con el texto leído (el resaltado vuelve a emitir
// textChanged al engancharse: suponerlo marcaba el archivo como modificado nada más abrirlo). Sin colores propios.
// 4.5: `operar(nombre, arg)` corre una operación de `gui_comun.edicion` (líneas, pares, plantillas y las que registre el
// studio) en un solo paso de deshacer. Apagado por omisión, lo enciende cada studio: `autocierre` (paréntesis y llaves),
// `autosangria` (Intro, Tab y Mayús+Tab), `resaltarLinea`, `resaltarPareja`; en el margen, los marcadores (clic en el
// número) y los `avisos` de una comprobación.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Item {
    id: raiz

    property var controlador: null                   // gui_comun.editor.ControladorEditor
    property string ruta: ""
    property string definicion: ""                   // «LaTeX», «Markdown», «YAML»…; vacía, sin resaltar
    property bool soloLectura: false
    // La revisión ortográfica de KDE (Sonnet), apagada por omisión: el estilo de KDE la enciende sola en todo TextArea
    // editable y, en código fuente (LaTeX, Markdown), subraya en rojo las órdenes y cualquier palabra que no sea del
    // idioma predeterminado de Sonnet (en_US en muchas instalaciones). La enciende el studio si el usuario lo pide.
    property bool revisarOrtografia: false
    property bool ajustarLineas: false
    property real tamanoLetra: 0                     // 0: el de la fuente monoespaciada del tema
    property bool conNumeros: true
    property var completar: null                     // function(textoAntes) -> {tipo, prefijo, elementos: [{texto, detalle, insertar}]}
    property var disparaCompletado: null             // function(textoAntes, tecla) -> bool: ¿abrir las sugerencias?
    property bool cargado: false
    property bool modificado: false
    property string original: ""                     // el texto como está en disco
    property var inicios: [0]                        // la posición de inicio de cada línea lógica
    property var lineasVisibles: []
    property bool autocierre: false                  // 4.5: ( [ { y los de `cierresExtra` se cierran solos y encierran lo elegido
    property string cierresExtra: ""                 // 4.5: delimitadores iguales a los dos lados («$» en LaTeX, «`» en Markdown)
    property bool autosangria: false                 // 4.5: Intro conserva la sangría; Tab y Mayús+Tab sangran lo elegido
    property bool resaltarLinea: false               // 4.5: la línea del cursor, con un tinte
    property bool resaltarPareja: false              // 4.5: el delimitador del cursor y su pareja (sin pareja, en el color de error)
    property bool conMarcadores: false               // 4.5: un clic en el número de línea pone o quita un marcador
    property var avisos: ({})                        // 4.5: {"12": "error" · "aviso"}: el punto en el margen
    property var pareja: []
    property var marcadores: []
    property var cambios: []                         // las líneas de los últimos cambios, para volver a ellas
    property int _cambio: -1
    readonly property alias area: area
    readonly property int lineaActual: lineaDe(area.cursorPosition)
    readonly property int columnaActual: area.cursorPosition - (inicios[lineaActual - 1] || 0)
    readonly property bool oscuro: (Kirigami.Theme.backgroundColor.r * 0.299 + Kirigami.Theme.backgroundColor.g * 0.587
                                    + Kirigami.Theme.backgroundColor.b * 0.114) < 0.5
    // el comentario de línea del lenguaje: [abre, cierra]
    readonly property var comentario: ({ LaTeX: ["% ", ""], BibTeX: ["% ", ""], Markdown: ["<!-- ", " -->"], HTML: ["<!-- ", " -->"],
                                         XML: ["<!-- ", " -->"], YAML: ["# ", ""], Python: ["# ", ""], Bash: ["# ", ""], Zsh: ["# ", ""],
                                         TOML: ["# ", ""], "INI Files": ["; ", ""], Perl: ["# ", ""], "R Script": ["# ", ""], Lua: ["-- ", ""],
                                         SQL: ["-- ", ""], JavaScript: ["// ", ""], TypeScript: ["// ", ""], QML: ["// ", ""], SCSS: ["// ", ""],
                                         CSS: ["/* ", " */"] })[definicion] || ["# ", ""]

    signal ctrlClic(int linea, int columna)
    signal guardado()
    signal zoomPedido(int paso)                      // 4.5: Ctrl+rueda

    Accessible.name: "Editor de " + raiz.ruta.split("/").pop()

    // ------------------------------------------------------------------ carga y estado
    function cargar() {
        original = controlador ? controlador.leer(ruta) : ""
        area.text = original
        area.cursorPosition = 0
        cargado = true
        modificado = false
        cambios = []; _cambio = -1
        recalcular(true)
        leerMarcadores()
    }
    function recargarDesdeDisco() {
        const pos = area.cursorPosition
        cargar()
        area.cursorPosition = Math.min(pos, area.length)
        if (controlador) { controlador.aceptarDisco(ruta); controlador.marcarModificado(ruta, false) }
    }
    // "" si guardó; «externo» si cambió fuera (y no se forzó); o el error
    function guardar(forzar) {
        if (!controlador) return "Sin controlador"
        const r = controlador.guardar(ruta, area.text, forzar === true)
        if (r === "") { original = area.text; modificado = false; guardado() }
        return r
    }
    onModificadoChanged: if (cargado && controlador) controlador.marcarModificado(ruta, modificado)

    // ------------------------------------------------------------------ líneas
    function recalcular(recienLeido) {
        const antes = inicios.length
        const t = area.text
        const lista = [0]
        let i = t.indexOf("\n")
        while (i >= 0) { lista.push(i + 1); i = t.indexOf("\n", i + 1) }
        inicios = lista
        if (recienLeido !== true && cargado && conMarcadores && controlador && lista.length !== antes)
            controlador.moverMarcadores(ruta, lineaDe(area.cursorPosition), lista.length - antes)
        visibles()
        buscarPareja()
    }
    function lineaDe(pos) {
        let lo = 0, hi = inicios.length - 1
        while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (inicios[mid] <= pos) lo = mid; else hi = mid - 1 }
        return lo + 1
    }
    function visibles() {
        const flick = desplazamiento.contentItem
        const arriba = flick.contentY, abajo = arriba + desplazamiento.height
        let lo = 0, hi = inicios.length - 1
        while (lo < hi) {
            const mid = (lo + hi) >> 1
            const r = area.positionToRectangle(inicios[mid])
            if (r.y + r.height < arriba) lo = mid + 1; else hi = mid
        }
        const salida = []
        for (let k = lo; k < inicios.length; k++) {
            const r = area.positionToRectangle(inicios[k])
            if (r.y > abajo) break
            salida.push({ n: k + 1, y: r.y - arriba, alto: r.height })
        }
        lineasVisibles = salida
    }
    function irALinea(linea, columna) {
        const n = Math.max(1, Math.min(linea, inicios.length))
        if (controlador && cargado) { if (lineaActual > 1) controlador.anotarLugar(ruta, lineaActual); controlador.anotarLugar(ruta, n) }
        irSinAnotar(n, columna)
    }
    function irSinAnotar(linea, columna) {           // 4.5: atrás y adelante no añaden lugares
        const n = Math.max(1, Math.min(linea, inicios.length))
        area.cursorPosition = Math.min(area.length, (inicios[n - 1] || 0) + Math.max(0, columna || 0))
        area.forceActiveFocus()
        centrarCursor()
    }
    function centrarCursor() {
        const flick = desplazamiento.contentItem
        const r = area.cursorRectangle
        if (r.y < flick.contentY || r.y + r.height > flick.contentY + desplazamiento.height)
            flick.contentY = Math.max(0, Math.min(flick.contentHeight - desplazamiento.height, r.y - desplazamiento.height / 3))
    }
    function seleccionar(inicio, fin) {
        area.select(inicio, fin)
        centrarCursor()
    }

    // ------------------------------------------------------------------ operaciones de edición (4.5)
    // Corre la operación sobre la selección; devuelve si hizo algo. Un solo paso de deshacer.
    function operar(operacion, arg) {
        if (!controlador) return false
        const r = controlador.operar(definicion, operacion, area.text, area.selectionStart, area.selectionEnd, arg || "")
        if (!r.hecho || (r.cambia && soloLectura)) return false
        const deLinea = lineaActual
        if (r.cambia) controlador.aplicarCambio(area.textDocument, r.desde, r.hasta, r.nuevo)
        if (r.inicio === r.fin) { area.deselect(); area.cursorPosition = r.fin } else area.select(r.inicio, r.fin)
        if (r.cambia) recalcular()
        else if (Math.abs(lineaActual - deLinea) > 10) { controlador.anotarLugar(ruta, deLinea); controlador.anotarLugar(ruta, lineaActual) }
        centrarCursor()
        return true
    }
    function buscarPareja() {
        pareja = resaltarPareja && controlador && area.selectionStart === area.selectionEnd ? controlador.parejaDe(area.text, area.cursorPosition) : []
    }
    function leerMarcadores() { marcadores = conMarcadores && controlador ? controlador.marcadoresDe(ruta) : [] }
    function anotarCambio() {
        const n = lineaDe(area.cursorPosition), u = cambios.length ? cambios[cambios.length - 1] : -10
        if (Math.abs(n - u) > 2) cambios = cambios.concat([n]).slice(-50)
        else { const l = cambios.slice(); l[l.length - 1] = n; cambios = l }
        _cambio = cambios.length
    }
    function irACambio(paso) {                       // −1: el cambio anterior; 1: el siguiente
        let k = _cambio + paso
        if (paso < 0 && k >= 0 && cambios[k] === lineaActual && k > 0) k--
        if (k < 0 || k >= cambios.length) return false
        _cambio = k
        irALinea(cambios[k], 0)
        return true
    }
    // Intro, Tab, los pares: true si la tecla ya quedó atendida
    function teclaDeEscritura(event) {
        if (soloLectura || (event.modifiers & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier))) return false
        const vacia = area.selectionStart === area.selectionEnd, p = area.cursorPosition
        if (autosangria) {
            if ((event.key === Qt.Key_Return || event.key === Qt.Key_Enter) && !(event.modifiers & Qt.ShiftModifier)) return operar("nueva_linea", "")
            if (event.key === Qt.Key_Backtab) { operar("desangrar", ""); return true }
            if (event.key === Qt.Key_Tab) {
                if (!vacia) return operar("sangrar", "") || true
                return operar("fragmento.expandir", "") || operar("plantilla", "  ")
            }
        }
        if (autocierre && event.text.length === 1) {
            const c = event.text, sigue = area.getText(p, p + 1)
            if (vacia && sigue === c && (")]}".indexOf(c) >= 0 || (cierresExtra.indexOf(c) >= 0 && area.getText(p - 1, p) !== "\\"))) { area.cursorPosition = p + 1; return true }
            if ("([{".indexOf(c) >= 0 || cierresExtra.indexOf(c) >= 0) return operar("abrir_par", c)
            if (event.key === Qt.Key_Backspace && vacia && p > 0) {
                const par = area.getText(p - 1, p + 1)
                if (["()", "[]", "{}"].indexOf(par) >= 0 || (par.length === 2 && par[0] === par[1] && cierresExtra.indexOf(par[0]) >= 0)) {
                    controlador.aplicarCambio(area.textDocument, p - 1, p + 1, "")
                    return true
                }
            }
        }
        return false
    }
    Connections { target: raiz.controlador; ignoreUnknownSignals: true; function onMarcadoresCambiados() { raiz.leerMarcadores() } }
    Timer { id: pausaPareja; interval: 80; onTriggered: raiz.buscarPareja() }

    // ------------------------------------------------------------------ comentar
    function comentar() {
        if (soloLectura) return
        const ab = comentario[0], ci = comentario[1]
        const a = lineaDe(area.selectionStart), b = lineaDe(Math.max(area.selectionStart, area.selectionEnd - (area.selectionEnd > area.selectionStart ? 1 : 0)))
        let todas = true
        for (let n = a; n <= b; n++) {
            const ini = inicios[n - 1], fin = n < inicios.length ? inicios[n] - 1 : area.length
            const linea = area.getText(ini, fin)
            if (linea.trim() !== "" && !linea.trim().startsWith(ab.trim())) todas = false
        }
        for (let n = b; n >= a; n--) {
            const ini = inicios[n - 1], fin = n < inicios.length ? inicios[n] - 1 : area.length
            const linea = area.getText(ini, fin)
            if (linea.trim() === "") continue
            if (todas) {
                // el JavaScript de QML no tiene trimStart ni trimEnd (sin ellos, descomentar fallaba con un TypeError)
                const sinSangria = linea.replace(/^\s+/, "")
                const sangria = linea.length - sinSangria.length
                let resto = sinSangria.slice(ab.trim().length).replace(/^ /, "")
                if (ci && resto.replace(/\s+$/, "").endsWith(ci.trim())) resto = resto.replace(/\s+$/, "").slice(0, -ci.trim().length).replace(/ $/, "")
                area.remove(ini, fin)
                area.insert(ini, linea.slice(0, sangria) + resto)
            } else {
                area.insert(fin, ci)
                area.insert(ini, ab)
            }
        }
    }

    // ------------------------------------------------------------------ autocompletado (opcional)
    function textoAntes() {
        const ini = inicios[lineaDe(area.cursorPosition) - 1] || 0
        return area.getText(ini, area.cursorPosition)
    }
    function abrirSugerencias(forzado) {
        if (typeof raiz.completar !== "function") return
        const r = raiz.completar(textoAntes(), forzado === true)
        if (!r || !r.tipo || !r.elementos || r.elementos.length === 0) { sugerencias.close(); return }
        sugerencias.prefijo = r.prefijo || ""
        sugerencias.tipo = r.tipo
        listaSugerencias.model = r.elementos
        listaSugerencias.currentIndex = 0
        const c = area.cursorRectangle
        sugerencias.x = Math.min(raiz.width - sugerencias.width, area.mapToItem(raiz, c.x, c.y).x)
        sugerencias.y = area.mapToItem(raiz, c.x, c.y + c.height).y
        sugerencias.open()
    }
    function aceptarSugerencia() {
        const e = listaSugerencias.model[listaSugerencias.currentIndex]
        if (!e) return
        const p = area.cursorPosition
        area.remove(p - sugerencias.prefijo.length, p)
        if (e.plantilla) { sugerencias.close(); raiz.operar("plantilla", e.plantilla); return }      // 4.5: un fragmento, con el cursor en su sitio
        area.insert(area.cursorPosition, e.insertar)
        if (e.cierre) {                              // el cierre va tras el cursor: \fra → \frac{|}{}
            const p0 = area.cursorPosition
            const resto = area.getText(p0, Math.min(area.length, p0 + e.cierre.length))
            if (resto !== e.cierre) area.insert(p0, e.cierre)
            area.cursorPosition = p0
        }
        sugerencias.close()
    }

    // ------------------------------------------------------------------ la vista
    RowLayout {
        anchors.fill: parent
        spacing: 0

        Item {
            id: margen
            visible: raiz.conNumeros
            Layout.fillHeight: true
            Layout.preferredWidth: metricas.advanceWidth("0") * Math.max(3, String(raiz.inicios.length).length) + Kirigami.Units.largeSpacing * (raiz.conMarcadores ? 3 : 2)
            clip: true
            Accessible.ignored: true
            Rectangle { anchors.fill: parent; color: Kirigami.Theme.alternateBackgroundColor }
            Repeater {
                model: raiz.lineasVisibles
                delegate: QQC2.Label {
                    id: numero
                    required property var modelData
                    readonly property string aviso: raiz.avisos[String(modelData.n)] || ""
                    readonly property bool marcada: raiz.marcadores.indexOf(modelData.n) >= 0
                    Rectangle {                          // el marcador (4.5): una banda del acento a la izquierda del número
                        visible: numero.marcada
                        width: Kirigami.Units.smallSpacing
                        height: Math.min(parent.height, metricas.height)
                        radius: width / 2
                        color: Kirigami.Theme.highlightColor
                    }
                    Rectangle {                          // el aviso de la comprobación (4.5)
                        visible: numero.aviso !== "" && numero.aviso !== "informacion"
                        x: Kirigami.Units.smallSpacing * 1.5
                        y: (Math.min(parent.height, metricas.height) - height) / 2
                        width: Kirigami.Units.smallSpacing * 1.5; height: width; radius: width / 2
                        color: numero.aviso === "error" ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.neutralTextColor
                    }
                    TapHandler { enabled: raiz.conMarcadores; onTapped: raiz.controlador.alternarMarcador(raiz.ruta, numero.modelData.n) }
                    x: 0
                    y: modelData.y
                    width: margen.width - Kirigami.Units.smallSpacing * 2
                    height: modelData.alto
                    horizontalAlignment: Text.AlignRight
                    verticalAlignment: Text.AlignVCenter
                    text: modelData.n
                    font: area.font
                    color: modelData.n === raiz.lineaActual ? Kirigami.Theme.textColor : Kirigami.Theme.disabledTextColor
                }
            }
        }
        Kirigami.Separator { Layout.fillHeight: true; visible: raiz.conNumeros }

        QQC2.ScrollView {
            id: desplazamiento
            Layout.fillWidth: true
            Layout.fillHeight: true
            QQC2.ScrollBar.horizontal.policy: raiz.ajustarLineas ? QQC2.ScrollBar.AlwaysOff : QQC2.ScrollBar.AsNeeded

            QQC2.TextArea {
                id: area
                readOnly: raiz.soloLectura
                Kirigami.SpellCheck.enabled: raiz.revisarOrtografia && !raiz.soloLectura
                textFormat: TextEdit.PlainText
                wrapMode: raiz.ajustarLineas ? TextEdit.Wrap : TextEdit.NoWrap
                font.family: Kirigami.Theme.fixedWidthFont.family
                font.pointSize: raiz.tamanoLetra > 0 ? raiz.tamanoLetra : Kirigami.Theme.fixedWidthFont.pointSize
                selectByMouse: true
                persistentSelection: true
                tabStopDistance: metricas.advanceWidth(" ") * 2
                Accessible.name: raiz.Accessible.name
                background: Rectangle {
                    color: Kirigami.Theme.backgroundColor
                    Rectangle {                          // la línea del cursor (4.5)
                        visible: raiz.resaltarLinea && area.activeFocus
                        width: parent.width
                        y: area.cursorRectangle.y; height: area.cursorRectangle.height
                        color: Qt.alpha(Kirigami.Theme.textColor, 0.06)
                    }
                    Repeater {                           // el delimitador del cursor y su pareja (4.5)
                        model: raiz.pareja.length === 2 ? raiz.pareja.filter(x => x >= 0) : []
                        delegate: Rectangle {
                            required property var modelData
                            readonly property rect sitio: { area.contentWidth; area.contentHeight; return area.positionToRectangle(modelData) }
                            x: sitio.x; y: sitio.y; height: sitio.height; width: metricas.advanceWidth("(")
                            radius: Kirigami.Units.cornerRadius / 2
                            color: Qt.alpha(raiz.pareja[1] < 0 ? Kirigami.Theme.negativeTextColor : Kirigami.Theme.highlightColor, 0.35)
                        }
                    }
                }

                onTextChanged: {
                    if (raiz.cargado) { raiz.modificado = area.text !== raiz.original; if (area.activeFocus) raiz.anotarCambio() }
                    temporizador.restart()
                }
                onWidthChanged: temporizador.restart()
                onCursorPositionChanged: {
                    if (sugerencias.opened && area.cursorPosition < sugerencias.inicio) sugerencias.close()
                    if (raiz.resaltarPareja) pausaPareja.restart()
                }

                Keys.onPressed: event => {
                    if (sugerencias.opened) {
                        if (event.key === Qt.Key_Down) { listaSugerencias.incrementCurrentIndex(); event.accepted = true; return }
                        if (event.key === Qt.Key_Up) { listaSugerencias.decrementCurrentIndex(); event.accepted = true; return }
                        if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter || event.key === Qt.Key_Tab) { raiz.aceptarSugerencia(); event.accepted = true; return }
                        if (event.key === Qt.Key_Escape) { sugerencias.close(); event.accepted = true; return }
                    }
                    if ((raiz.autocierre || raiz.autosangria) && raiz.teclaDeEscritura(event)) event.accepted = true
                }
                Keys.onReleased: event => {
                    if (typeof raiz.disparaCompletado !== "function") return
                    if (event.key === Qt.Key_Backspace && sugerencias.opened) { raiz.abrirSugerencias(false); return }
                    if (event.text === "") return
                    if (raiz.disparaCompletado(raiz.textoAntes(), event.text)) raiz.abrirSugerencias(false)
                    else if (sugerencias.opened) sugerencias.close()
                }

                WheelHandler { acceptedModifiers: Qt.ControlModifier; onWheel: event => raiz.zoomPedido(event.angleDelta.y > 0 ? 1 : -1) }
                TapHandler {
                    acceptedModifiers: Qt.ControlModifier
                    onTapped: (punto) => {
                        const pos = area.positionAt(punto.position.x, punto.position.y)
                        area.cursorPosition = pos
                        raiz.ctrlClic(raiz.lineaDe(pos), pos - raiz.inicios[raiz.lineaDe(pos) - 1])
                    }
                }
            }
        }
    }

    Connections {
        target: desplazamiento.contentItem
        function onContentYChanged() { raiz.visibles() }
        function onHeightChanged() { raiz.visibles() }
    }
    Timer { id: temporizador; interval: 60; onTriggered: raiz.recalcular() }
    FontMetrics { id: metricas; font: area.font }

    Loader {
        active: raiz.definicion !== ""
        source: "ResaltadoEditor.qml"
        onLoaded: { item.nombreDefinicion = raiz.definicion; item.oscuro = Qt.binding(() => raiz.oscuro); item.textEdit = area }
    }

    QQC2.Popup {
        id: sugerencias
        property string prefijo: ""
        property string tipo: ""
        property int inicio: area.cursorPosition - prefijo.length
        width: Kirigami.Units.gridUnit * 24
        height: Math.min(Kirigami.Units.gridUnit * 12, listaSugerencias.contentHeight + topPadding + bottomPadding)
        padding: 1
        focus: false
        closePolicy: QQC2.Popup.CloseOnPressOutside
        contentItem: ListView {
            id: listaSugerencias
            clip: true
            keyNavigationEnabled: false
            Accessible.name: "Sugerencias"
            delegate: QQC2.ItemDelegate {
                required property var modelData
                required property int index
                width: listaSugerencias.width
                highlighted: ListView.isCurrentItem
                onClicked: { listaSugerencias.currentIndex = index; raiz.aceptarSugerencia() }
                contentItem: RowLayout {
                    spacing: Kirigami.Units.smallSpacing
                    QQC2.Label { text: modelData.texto; font.family: Kirigami.Theme.fixedWidthFont.family; elide: Text.ElideRight; Layout.maximumWidth: parent.width * 0.55 }
                    QQC2.Label { text: modelData.detalle || ""; color: Kirigami.Theme.disabledTextColor; elide: Text.ElideRight; Layout.fillWidth: true; font: Kirigami.Theme.smallFont }
                }
            }
        }
    }
}
