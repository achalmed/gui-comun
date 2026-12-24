pragma Singleton
// Diseno (4.6) — las medidas con nombre de la familia: lo que antes cada studio escribía como «smallSpacing * 2» o
// «gridUnit * 42» tiene aquí un nombre y un solo valor. No trae colores ni fuentes propios: todo se deriva de
// Kirigami.Theme y Kirigami.Units, así que sigue al esquema, a la fuente y a las animaciones que el usuario eligió en
// Plasma (con las animaciones apagadas, las duraciones valen 0).
//
//     import GuiComun.Diseno
//     spacing: Diseno.separacion   ·   radius: Diseno.radio   ·   color: Diseno.colorNivel("negativo")
//
// Vive en su propio módulo (`GuiComun.Diseno`) y no en el `qmldir` de GuiComun: Qt resuelve los singletons de una carpeta
// al cargar cualquier archivo suyo, y este importa Kirigami (ver EstiloSeleccion).
import QtQuick
import org.kde.kirigami as Kirigami
import "../colores.js" as Colores

QtObject {
    // ---- espacio: una escala de cinco pasos; entre controles de un grupo, entre grupos, entre secciones ----
    readonly property real fino: Math.round(Kirigami.Units.smallSpacing / 2)
    readonly property real ajustado: Kirigami.Units.smallSpacing
    readonly property real separacion: Kirigami.Units.smallSpacing * 2
    readonly property real holgado: Kirigami.Units.largeSpacing * 2
    readonly property real seccion: Kirigami.Units.gridUnit * 2
    // el margen de una página de contenido y el ancho que se lee cómodo (unas 75 letras por línea)
    readonly property real margenPagina: Kirigami.Units.largeSpacing * 2
    readonly property real anchoLectura: Kirigami.Units.gridUnit * 42
    readonly property real anchoFormulario: Kirigami.Units.gridUnit * 30
    readonly property real anchoPanel: Kirigami.Units.gridUnit * 18

    // ---- forma ----
    readonly property real radio: Kirigami.Units.cornerRadius
    readonly property real trazo: 1
    readonly property real trazoGrueso: Math.max(2, Math.round(Kirigami.Units.smallSpacing / 2))

    // ---- filas: el alto según la densidad («compacta», «normal», «amplia»); el objetivo mínimo de un clic ----
    function altoFila(densidad) {
        const g = Kirigami.Units.gridUnit
        return Math.round(densidad === "compacta" ? g * 1.4 : densidad === "amplia" ? g * 2.2 : g * 1.8)
    }
    readonly property real objetivoMinimo: Kirigami.Units.gridUnit * 1.4

    // ---- movimiento: breve para lo que responde al ratón, medio para lo que cambia de lugar, largo para lo que entra ----
    readonly property int breve: Kirigami.Units.shortDuration
    readonly property int medio: Kirigami.Units.longDuration
    readonly property int largo: Kirigami.Units.veryLongDuration
    readonly property int curva: Easing.OutCubic

    // ---- capas del texto sobre el fondo: al pasar el ratón, al pulsar, un pozo, un borde ----
    readonly property real alfaSobre: 0.06
    readonly property real alfaPulsado: 0.12
    readonly property real alfaPozo: 0.04
    readonly property real alfaBorde: 0.2
    function capa(alfa) { return Qt.alpha(Kirigami.Theme.textColor, alfa) }
    readonly property color borde: capa(alfaBorde)

    // ---- texto tenue (4.7): el color del texto al 72 %, no `disabledTextColor` (que es para lo desactivado y no llega
    // a 4,5:1 sobre todos los fondos). Al ser una transparencia se mezcla con lo que tenga debajo y conserva el contraste
    // en claro, en oscuro y sobre un pozo o una ventana translúcida ----
    readonly property real alfaTenue: 0.72
    readonly property color textoTenue: capa(alfaTenue)
    // la razón de contraste de WCAG 2 de un texto (con su alfa) sobre un fondo, y los grados de tono entre dos colores
    function contraste(texto, fondo) { return Colores.contraste(texto, fondo) }
    function distanciaTono(a, b) { return Colores.distanciaTono(a, b) }

    // ---- acento (4.7): el del tema, salvo que se confunda con el color de los errores (menos de 25° de tono en
    // CIELAB: Lliphi Oscuro); entonces, el del texto. `evitarConfusion: false` lo deja siempre en el del tema ----
    property bool evitarConfusion: true
    readonly property bool acentoConfuso: Colores.seConfunden(Kirigami.Theme.highlightColor, Kirigami.Theme.negativeTextColor)
    readonly property color acento: evitarConfusion && acentoConfuso ? Kirigami.Theme.textColor : Kirigami.Theme.highlightColor
    readonly property color sobreAcento: evitarConfusion && acentoConfuso ? Kirigami.Theme.backgroundColor : Kirigami.Theme.highlightedTextColor

    // ---- letra: la cifra de un indicador y el rótulo en versalitas de un grupo ----
    readonly property real puntosCifra: Kirigami.Theme.defaultFont.pointSize * 1.45
    readonly property real puntosTitular: Kirigami.Theme.defaultFont.pointSize * 1.2

    // ---- niveles: el significado de un estado («positivo», «neutro», «negativo», «activo»; otro: tenue) ----
    readonly property bool oscuro: Kirigami.ColorUtils.brightnessForColor(Kirigami.Theme.backgroundColor) === Kirigami.ColorUtils.Dark
    function colorNivel(nivel) {
        switch (nivel) {
        case "positivo": return Kirigami.Theme.positiveTextColor
        case "neutro": return Kirigami.Theme.neutralTextColor
        case "negativo": return Kirigami.Theme.negativeTextColor
        case "activo": return acento
        default: return Kirigami.Theme.disabledTextColor
        }
    }
    function fondoNivel(nivel) {
        switch (nivel) {
        case "positivo": return Kirigami.Theme.positiveBackgroundColor
        case "neutro": return Kirigami.Theme.neutralBackgroundColor
        case "negativo": return Kirigami.Theme.negativeBackgroundColor
        case "activo": return Qt.alpha(acento, 0.15)
        default: return capa(0.08)
        }
    }
    // el nivel de una medida que se llena (un disco, una cuota): pasa a «neutro» en `aviso` y a «negativo» en `critico`
    function nivelDeMedida(fraccion, aviso, critico) {
        return fraccion >= critico ? "negativo" : fraccion >= aviso ? "neutro" : "activo"
    }
}
