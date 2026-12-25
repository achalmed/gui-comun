pragma Singleton
// EstiloSeleccion (4.4) — cómo se marca lo elegido en las listas, tablas y la navegación de la familia.
//
// Con el esquema predeterminado, el tinte del acento con su marca a la izquierda (4.2). Con el esquema «como Dolphin»
// (`aplicacionStudio.esquemas.seleccionLlena`), un bloque lleno del color de selección como lo pinta Dolphin con
// Kvantum (la selección al 65 % sobre el fondo de la fila), sin marca y con el texto en `highlightedTextColor`.
//
//     color: elegida ? EstiloSeleccion.fondo(Kirigami.Theme.backgroundColor, Kirigami.Theme.highlightColor, 0.22) : …
//     Rectangle { visible: elegida && EstiloSeleccion.conMarca … }                 // la marca
//     color: elegida ? EstiloSeleccion.texto(Kirigami.Theme.textColor, Kirigami.Theme.highlightedTextColor) : …
//
// Sin importar Kirigami a propósito: Qt resuelve los singletons del qmldir al cargar cualquier archivo de la carpeta, y
// quien carga un componente suelto sin Kirigami (las pruebas del visor PDF de LaTeX Studio) no podría.
//
// 4.7: si el acento del tema se confunde con el color de los errores (Lliphi Oscuro: los dos rojos), lo elegido en
// tinte y los botones principales pasan al color del texto, que no se lee como error. La medida es la distancia de
// tono en CIELAB (`colores.js`: menos de 25° con croma en los dos). Como este archivo no ve Kirigami, `negativo` y
// `neutro` se los da `VentanaBase`; sin ellos nada cambia. El bloque lleno «como Dolphin» conserva su color.
import QtQuick
import "colores.js" as Colores

QtObject {
    // 4.7: el color de los errores y el del texto del tema; los fija VentanaBase (`acentoSeguro`)
    property color negativo: "transparent"
    property color neutro: "transparent"
    property color fondoVentana: "transparent"          // 4.7.1
    readonly property bool activo: negativo.a > 0 && neutro.a > 0
    function distanciaTono(a, b) { return Colores.distanciaTono(a, b) }
    function seConfunden(a, b) { return Colores.seConfunden(a, b) }
    function confuso(tono) { return activo && Colores.seConfunden(tono, negativo) }
    // el acento que se puede usar para marcar lo elegido o rellenar un botón: el del tema, o el del texto si aquel
    // se confunde con el de los errores
    function acento(tono) { return confuso(tono) ? neutro : tono }
    // el color de lo escrito sobre ese acento: `sobre` (el del tema) o, si el acento pasó a ser el del texto, el fondo
    // de la ventana (4.7.1; dentro de un botón, `fondo` es el del botón: un gris que parecía apagado)
    function sobreAcento(tono, sobre, fondo) { return confuso(tono) ? (fondoVentana.a > 0 ? fondoVentana : fondo) : sobre }

    readonly property var esquemas: typeof aplicacionStudio !== "undefined" && aplicacionStudio
                                    ? (aplicacionStudio.esquemas ?? null) : null
    readonly property bool llena: esquemas ? esquemas.seleccionLlena : false
    readonly property real alfa: esquemas ? esquemas.alfaSeleccion : 0.65
    readonly property bool conMarca: !llena

    // el fondo de lo elegido sobre `base`: el bloque lleno o el tinte de `tinte` (el de cada componente)
    function fondo(base, tono, tinte) { return llena ? teñir(base, tono, alfa) : teñir(base, acento(tono), tinte) }
    // lo mismo que `Kirigami.ColorUtils.tintWithAlpha(base, acento, a)`
    function teñir(base, acento, a) {
        const t = acento.a * a, r = 1 - t
        return Qt.rgba(acento.r * t + base.r * r, acento.g * t + base.g * r, acento.b * t + base.b * r, t + r * base.a)
    }
    // el color de un texto de lo elegido: el resaltado sobre el bloque lleno, el suyo sobre el tinte
    function texto(normal, resaltado) { return llena ? resaltado : normal }
}
