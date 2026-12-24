// MenuDeRuta (4.7) — el menú contextual de una ruta: abrir con su aplicación, mostrar en el gestor de archivos
// (señalada) y copiar la ruta. Lo hace el `Escritorio` de la aplicación, con su error presentable si no se puede; tres
// studios llevaban su copia. Las órdenes propias de un studio se declaran dentro y van al final.
//     MenuDeRuta { id: menuRuta; onCopiada: ruta => mensajes.mostrarPista("Ruta copiada") }
//     TapHandler { acceptedButtons: Qt.RightButton; onTapped: menuRuta.abrirEn(fila.ruta, fila.esCarpeta) }
// No se llama MenuRuta: así se llaman las copias de Pichay y Filesystem, que tienen otras propiedades.
import QtQuick
import QtQuick.Controls as QQC2

QQC2.Menu {
    id: menu
    property string ruta: ""
    property bool carpeta: false
    property var escritorio: typeof aplicacionStudio !== "undefined" && aplicacionStudio ? aplicacionStudio.escritorio : null
    readonly property bool posible: escritorio !== null && ruta !== ""
    signal copiada(string ruta)

    function abrirEn(ruta, carpeta) { menu.ruta = ruta; menu.carpeta = !!carpeta; popup() }
    function abrir() { return posible && (carpeta ? escritorio.abrirCarpeta(ruta) : escritorio.abrirConAplicacion(ruta)) }
    function mostrar() { return posible && escritorio.mostrarEnDolphin(ruta) }
    function copiar() {
        if (!posible || !escritorio.copiarTexto(ruta)) return false
        copiada(ruta)
        return true
    }

    QQC2.MenuItem {
        objectName: "menuRutaAbrir"
        text: menu.carpeta ? "Abrir la carpeta" : "Abrir con su aplicación"
        icon.name: menu.carpeta ? "folder-open" : "document-open"
        enabled: menu.posible
        onTriggered: menu.abrir()
    }
    QQC2.MenuItem {
        objectName: "menuRutaMostrar"
        text: menu.escritorio && menu.escritorio.hayDolphin ? "Mostrar en Dolphin" : "Mostrar en su carpeta"
        icon.name: "system-file-manager"
        enabled: menu.posible
        onTriggered: menu.mostrar()
    }
    QQC2.MenuSeparator {}
    QQC2.MenuItem {
        objectName: "menuRutaCopiar"
        text: "Copiar la ruta"
        icon.name: "edit-copy"
        enabled: menu.posible
        onTriggered: menu.copiar()
    }
}
