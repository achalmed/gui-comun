// IconoTenido (4.7) — un icono del tema pintado del color que se le da, con cualquier tema de iconos. `Kirigami.Icon`
// con `isMask` solo recolorea los iconos que traen la hoja de estilo de Breeze: uno simbólico de Colloid o Papirus con
// su color escrito sale oscuro sobre un esquema oscuro. Este usa el icono de máscara (`gui_comun.iconos`); uno de
// varios colores se deja como viene, para no volverlo una mancha. Sin `Aplicacion` (un motor propio), es un
// `Kirigami.Icon` con `isMask`. Decorativo: quien lo usa ya dice con texto lo que el icono dibuja.
//     IconoTenido { source: "data-warning"; color: Diseno.colorNivel("neutro") }
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: raiz
    property string source: ""
    property color color: Kirigami.Theme.textColor
    readonly property var iconos: typeof aplicacionStudio !== "undefined" && aplicacionStudio && aplicacionStudio.iconos
                                  ? aplicacionStudio.iconos : null
    readonly property bool propio: iconos !== null

    implicitWidth: Kirigami.Units.iconSizes.small
    implicitHeight: implicitWidth
    Accessible.ignored: true

    Image {
        anchors.fill: parent
        visible: raiz.propio && raiz.source !== ""
        source: visible ? "image://gui-comun-icono/" + encodeURIComponent(raiz.source) + "?" + raiz.color.toString().substring(1) : ""
        sourceSize: Qt.size(Math.round(raiz.width * Screen.devicePixelRatio), Math.round(raiz.height * Screen.devicePixelRatio))
        smooth: true
    }
    Kirigami.Icon {
        anchors.fill: parent
        visible: !raiz.propio && raiz.source !== ""
        source: raiz.source
        color: raiz.color
        isMask: true
    }
}
