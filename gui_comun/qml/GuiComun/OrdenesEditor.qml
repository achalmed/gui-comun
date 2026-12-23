// OrdenesEditor (4.5) — atiende las órdenes de edición que registra `gui_comun.acciones_edicion`: el `onPedir` del studio
// le pasa cada petición y sigue con las suyas si devuelve false. Trae sus diálogos (el dato corto, los fragmentos, el
// análisis). `espacio` es la vista de escritura del studio: `editorActual`, `editorDe(ruta)` y `abrir(ruta, linea)`.
//     OrdenesEditor { id: ordenes; espacio: escritura; controlador: studio.editor; fragmentos: studio.fragmentos
//                     onBuscarProyecto: texto => …; onZoom: paso => …; onAviso: (texto, tipo) => … }
//     function onPedir(nombre, datos) { if (ordenes.atender(nombre, datos)) return; switch (nombre) { … } }
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: raiz

    property var espacio: null
    property var controlador: null
    property var fragmentos: null
    signal buscarProyecto(string texto)
    signal zoom(int paso)
    signal aviso(string texto, string tipo)
    visible: false

    function editor() { return espacio ? espacio.editorActual : null }
    function operar(op, arg) {
        const e = editor()
        if (!e) return false
        const hecho = e.operar(op, arg || "")
        e.area.forceActiveFocus()
        return hecho
    }
    // la operación en varios archivos: cada uno en su editor, sin guardar (se ve, se deshace y se guarda)
    function operarEn(rutas, op, arg, hecho) {
        const actual = editor() ? editor().ruta : ""
        for (const r of rutas) if (!espacio.editorDe(r)) controlador.abrir(r)
        Qt.callLater(() => {
            let n = 0, protegidos = 0
            for (const r of rutas) {
                const e = espacio.editorDe(r)
                if (!e) continue
                if (e.soloLectura) { protegidos++; continue }
                if (e.operar(op, arg)) n++
            }
            if (actual) controlador.fijarActual(actual)
            raiz.aviso(n === 0 ? "No había nada que cambiar." : (hecho || "Cambiado") + " en " + n + " archivo" + (n === 1 ? "" : "s") + ", sin guardar: revísalo y guarda todo, o deshazlo en cada uno."
                       + (protegidos ? " " + protegidos + " de solo lectura, sin tocar." : ""), "informacion")
        })
    }
    function irA(lugar) { if (lugar && lugar.ruta) espacio.abrir(lugar.ruta, lugar.linea) }

    function atender(nombre, datos) {
        const e = editor()
        switch (nombre) {
        case "operar": operar(datos.op, datos.arg); return true
        case "operar_en": operarEn(datos.rutas, datos.op, datos.arg, datos.hecho); return true
        case "preguntar":
            if (e) dialogoTexto.pedir(datos, t => raiz.operar(datos.op, datos.plantilla ? datos.plantilla.split("%t").join(t) : t))
            return true
        case "pegar_escapado": operar("pegar.escapado", controlador.portapapeles()); return true
        case "recorrer": {
            const l = controlador.recorrer(datos.paso)
            if (l.ruta) { controlador.abrir(l.ruta); Qt.callLater(() => { const x = raiz.espacio.editorDe(l.ruta); if (x) x.irSinAnotar(l.linea) }) }
            return true
        }
        case "cambio": if (e) e.irACambio(datos.paso); return true
        case "marcador": if (e) controlador.alternarMarcador(e.ruta, e.lineaActual); return true
        case "marcador_vecino": if (e) irA(controlador.marcadorVecino(e.ruta, e.lineaActual, datos.paso)); return true
        case "marcadores_quitar": controlador.quitarMarcadores(); return true
        case "zoom": zoom(datos.paso); return true
        case "analizar":
            if (e) {
                const a = e.area, elegido = a.selectionEnd > a.selectionStart
                dialogoAnalisis.desde = elegido ? a.selectionStart : 0
                dialogoAnalisis.mostrar(controlador.analizar(e.definicion, elegido ? a.selectedText.replace(/\u2029/g, "\n") : a.text),
                                        elegido ? "lo elegido" : e.ruta.split("/").pop())
            }
            return true
        case "fragmentos": dialogoFragmentos.abrir(); return true
        case "fragmento_nuevo": if (e) dialogoFragmentos.abrirNuevo(e.area.selectedText.replace(/\u2029/g, "\n").replace(/%/g, "%%")); return true
        case "buscar_proyecto": {
            const s = e ? e.area.selectedText : ""
            buscarProyecto(s.indexOf("\u2029") < 0 ? s : "")
            return true
        }
        }
        return false
    }

    DialogoTexto { id: dialogoTexto }
    DialogoAnalisis {
        id: dialogoAnalisis
        property int desde: 0
        onIrA: (inicio, fin) => { const e = raiz.editor(); if (e) { e.area.select(desde + inicio, desde + fin); e.centrarCursor(); e.area.forceActiveFocus() } }
    }
    DialogoFragmentos {
        id: dialogoFragmentos
        controlador: raiz.fragmentos
        puedeInsertar: raiz.editor() !== null && !raiz.editor().soloLectura
        onInsertar: texto => raiz.operar("plantilla", texto)
    }
}
