"""4.7, lo que pidieron las sesiones de modernización al marco (tabla «Para promover a gui-comun» del programa): se
comprueba lo que hace cada cosa nueva, no solo que cargue (eso es `test_qml.py`)."""
import pytest

from apoyo_47 import CLARO, OSCURO, OSCURO_ROJO, esquema, medir
from conftest import requiere_kirigami

COLORES = """
    function hex(c) { return Qt.rgba(c.r, c.g, c.b, 1).toString() }
    QQC2.Pane { id: vista; Kirigami.Theme.colorSet: Kirigami.Theme.View; Kirigami.Theme.inherit: false
                property color fondo: Kirigami.Theme.backgroundColor; property color texto: Kirigami.Theme.textColor }
    QQC2.Pane { id: marco; Kirigami.Theme.colorSet: Kirigami.Theme.Window; Kirigami.Theme.inherit: false
                property color fondo: Kirigami.Theme.backgroundColor }
    BotonPrincipal { id: principal; text: "Guardar" }
"""
MEDIDA_COLORES = """
    r.fondo = hex(vista.fondo); r.acentoTema = hex(Kirigami.Theme.highlightColor)
    r.alfa = Diseno.alfaTenue
    r.contrasteVista = Diseno.contraste(Diseno.textoTenue, vista.fondo)
    r.contrasteMarco = Diseno.contraste(Diseno.textoTenue, marco.fondo)
    r.contrastePozo = Diseno.contraste(Diseno.textoTenue, Kirigami.ColorUtils.tintWithAlpha(vista.fondo, vista.texto, Diseno.alfaPozo))
    r.negroBlanco = Diseno.contraste(Qt.rgba(0, 0, 0, 1), Qt.rgba(1, 1, 1, 1))
    r.confuso = Diseno.acentoConfuso; r.acento = hex(Diseno.acento); r.sobreAcento = hex(Diseno.sobreAcento)
    r.activo = hex(Diseno.colorNivel("activo")); r.texto = hex(Kirigami.Theme.textColor)
    r.tono = Diseno.distanciaTono(Kirigami.Theme.highlightColor, Kirigami.Theme.negativeTextColor)
    r.gris = Diseno.distanciaTono(Qt.rgba(0.5, 0.5, 0.5, 1), Kirigami.Theme.negativeTextColor)
    r.seleccion = hex(EstiloSeleccion.acento(Kirigami.Theme.highlightColor)); r.estiloActivo = EstiloSeleccion.activo
    r.boton = hex(principal.relleno); r.botonTinta = hex(principal.tinta)
    r.contrasteBoton = Diseno.contraste(principal.tinta, principal.relleno)
"""


@requiere_kirigami
@pytest.mark.parametrize("nombre,colores", [("claro", CLARO), ("oscuro", OSCURO), ("oscuro-rojo", OSCURO_ROJO)])
def test_texto_tenue_y_acento_seguro(nombre, colores, tmp_path):
    """`Diseno.textoTenue` (el texto al 72 %) llega a 4,5:1 en claro y en oscuro, sobre la vista, el marco y un pozo; y
    el acento solo deja de ser el del tema cuando se confunde con el color de los errores (menos de 25° de tono)."""
    r = medir(tmp_path, COLORES, MEDIDA_COLORES, raiz="VentanaBase", esquema=esquema(tmp_path, nombre, **colores))
    if r["fondo"] != "#%02x%02x%02x" % colores["fondo"]:
        pytest.skip("sin el tema de plataforma de KDE no se puede fijar el esquema")
    assert r["alfa"] == 0.72 and 20.9 < r["negroBlanco"] <= 21
    for clave in ("contrasteVista", "contrasteMarco", "contrastePozo"):
        assert r[clave] >= 4.5, (clave, r[clave])
    assert r["gris"] == 180                       # un gris no tiene tono: no se confunde con nada
    rojo = nombre == "oscuro-rojo"
    assert r["confuso"] is rojo and (r["tono"] < 25) is rojo and r["estiloActivo"] is True
    if rojo:      # lo elegido, lo activo y el botón principal, en el color del texto; lo escrito encima, en el del fondo
        assert r["acento"] == r["texto"] == r["activo"] == r["seleccion"] == r["boton"]
        assert r["sobreAcento"] == r["fondo"] == r["botonTinta"]
    else:
        assert r["acento"] == r["acentoTema"] == r["activo"] == r["seleccion"] == r["boton"]
    assert r["contrasteBoton"] >= 4.5 or not rojo


@requiere_kirigami
def test_acento_seguro_se_puede_apagar(tmp_path):
    r = medir(tmp_path, "    acentoSeguro: false\n" + COLORES, MEDIDA_COLORES, raiz="VentanaBase", esquema=esquema(tmp_path, "oscuro-rojo", **OSCURO_ROJO))
    if r["fondo"] != "#242424":
        pytest.skip("sin el tema de plataforma de KDE no se puede fijar el esquema")
    assert r["confuso"] is True and r["acento"] == r["acentoTema"] == r["seleccion"] == r["boton"] and r["estiloActivo"] is False


MEDIDAS = """
    ColumnLayout {
        id: columna
        anchors.fill: parent
        TiraIndicadores {
            id: tira; Layout.fillWidth: true
            indicadores: [{clave: "a", valor: "12", rotulo: "Uno", detalle: "un detalle larguísimo que no cabe de ninguna manera en su columna", detalleCorto: "largo", prioridad: 2},
                          {clave: "b", valor: "3", rotulo: "Dos", prioridad: 0, elegida: true, alternable: true, interactiva: true},
                          {clave: "c", valor: "7", rotulo: "Tres", prioridad: 1, icono: "folder"}]
        }
        Item { id: debajo; Layout.fillWidth: true; Layout.fillHeight: true }
    }
    TiraIndicadores { id: prioridad; width: Kirigami.Units.gridUnit * 23; alEstrechar: "prioridad"; indicadores: tira.indicadores }
    TiraIndicadores { id: renglones; width: Kirigami.Units.gridUnit * 23; indicadores: tira.indicadores }
    BarraMedida { id: propia; width: 300; valor: 0.4; color: "#336699"; marca: 0.6; aviso: 0.3; critico: 0.9; texto: "3,2 GB"; anchoTexto: 90; descripcion: "Fotos" }
    BarraMedida { id: normal; width: 300; valor: 0.4; texto: "40 %" }
    AnilloProgreso { id: anillo; valor: 0.5; marca: 0.8 }
    AnilloProgreso { id: anilloSin; valor: 0.5 }
    Indicador { id: cifra; valor: "4"; rotulo: "Sucios"; detalle: "mostrando solo estos"; alternable: true; interactiva: true; icono: "folder" }
    EtiquetaNivel { id: etiqueta; text: "corre"; nivel: "positivo"; icono: "media-playback-start" }
    function buscar(raiz, nombre) {
        const pila = [raiz]
        while (pila.length) { const o = pila.pop(); if (o.objectName === nombre) return o
                              const hijos = o.children || []; for (let i = 0; i < hijos.length; i++) pila.push(hijos[i]) }
        return null
    }
    function anchos(t) { const a = []; for (let i = 0; i < t.children.length; i++) if (t.children[i].modelData !== undefined) a.push(Math.round(t.children[i].width)); return a }
"""
MEDIDA_MEDIDAS = """
    r.altoTira = tira.height; r.altoDebajo = debajo.height; r.altoColumna = columna.height
    r.anchos = anchos(tira); r.columnas = tira.columns; r.estrecha = tira.estrecha
    r.prioridad = prioridad.visibles.map(d => d.clave); r.ocultas = prioridad.ocultas; r.columnasPrioridad = prioridad.columns
    r.renglones = renglones.visibles.length; r.columnasRenglones = renglones.columns; r.estrechaRenglones = renglones.estrecha
    r.tono = Qt.colorEqual(propia.tono, "#336699"); r.nivelPropia = propia.nivelEfectivo
    const marca = buscar(propia, "marcaMedida"); r.marcaVisible = marca.visible; r.marcaX = (marca.x + marca.width / 2) / marca.parent.width
    r.marcaNormal = buscar(normal, "marcaMedida").visible; r.tonoNormal = Qt.colorEqual(normal.tono, Diseno.colorNivel("activo"))
    r.nombrePropia = propia.Accessible.name
    r.anillo = anillo.conMarca; r.anilloSin = anilloSin.conMarca; r.nombreAnillo = anillo.Accessible.name
    r.antes = [cifra.Accessible.checkable, cifra.Accessible.checked, buscar(cifra.background, "fondoElegida").visible]
    cifra.elegida = true
    r.despues = [cifra.Accessible.checkable, cifra.Accessible.checked, buscar(cifra.background, "fondoElegida").visible]
    r.iconoPropio = buscar(etiqueta, "iconoNivel").propio; r.iconoColor = Qt.colorEqual(buscar(etiqueta, "iconoNivel").color, etiqueta.color)
"""


@requiere_kirigami
def test_medidas_e_indicadores_47(tmp_path):
    r = medir(tmp_path, MEDIDAS, MEDIDA_MEDIDAS)
    # la tira no se reparte el alto con lo de debajo: mide lo que sus cifras
    assert r["altoTira"] < r["altoColumna"] / 3 and r["altoDebajo"] > r["altoColumna"] / 2
    # columnas iguales aunque un detalle sea larguísimo
    assert r["columnas"] == 3 and len(r["anchos"]) == 3 and max(r["anchos"]) - min(r["anchos"]) <= 1 and not r["estrecha"]
    # forma estrecha: por prioridad se quedan las que caben, en su orden; por omisión, todas en más renglones
    assert r["prioridad"] == ["b", "c"] and r["ocultas"] == ["a"] and r["columnasPrioridad"] == 2
    assert r["renglones"] == 3 and r["columnasRenglones"] == 2 and r["estrechaRenglones"]
    # la barra: el color propio manda sobre el nivel (que sigue calculándose), la marca cae en su sitio
    assert r["tono"] and r["nivelPropia"] == "neutro" and r["marcaVisible"] and abs(r["marcaX"] - 0.6) < 0.02
    assert not r["marcaNormal"] and r["tonoNormal"]
    assert r["nombrePropia"] == "Fotos: 3,2 GB, umbral en 60 %"
    assert r["anillo"] and not r["anilloSin"] and r["nombreAnillo"].endswith("umbral en 80 %")
    # la cifra elegida: marcada para el lector de pantalla y con el fondo de selección
    assert r["antes"] == [True, False, False] and r["despues"] == [True, True, True]
    # el icono de la etiqueta lo pinta la base con el color del nivel
    assert r["iconoPropio"] and r["iconoColor"]


def test_iconos_tenidos(app, tmp_path):
    """Un icono de un color se pinta del color pedido aunque el tema lo traiga oscuro y sin hoja de estilo; uno de
    varios colores no se toca; lo que llena el cuadro no es simbólico."""
    from gui_comun import iconos
    from gui_comun.qt import QColor, QIcon, QImage, QPainter, QSize
    tema = tmp_path / "iconos" / "prueba"
    (tema / "32x32" / "actions").mkdir(parents=True)
    (tema / "index.theme").write_text("[Icon Theme]\nName=prueba\nDirectories=32x32/actions\n\n[32x32/actions]\nSize=32\nType=Fixed\n", encoding="utf-8")

    def dibujar(nombre, pintar):
        img = QImage(32, 32, QImage.Format.Format_ARGB32_Premultiplied)
        img.fill(0)
        p = QPainter(img); pintar(p); p.end()
        img.save(str(tema / "32x32" / "actions" / f"{nombre}.png"))
    dibujar("trazo-symbolic", lambda p: p.fillRect(6, 14, 20, 4, QColor(35, 38, 41)))
    dibujar("dos-colores", lambda p: (p.fillRect(4, 4, 24, 12, QColor(246, 116, 0)), p.fillRect(4, 16, 24, 12, QColor(255, 255, 255))))
    dibujar("bloque", lambda p: p.fillRect(1, 1, 30, 30, QColor(35, 38, 41)))
    rutas, nombre = QIcon.themeSearchPaths(), QIcon.themeName()
    QIcon.setThemeSearchPaths([str(tmp_path / "iconos")]); QIcon.setThemeName("prueba")
    try:
        proveedor, consulta = iconos.ProveedorIconos(), iconos.Iconos()
        tenido = proveedor.requestImage("trazo-symbolic?ff00ff00", None, QSize(32, 32))
        assert tenido.pixelColor(16, 16) == QColor(0, 255, 0) and tenido.pixelColor(2, 2).alpha() == 0
        intacto = proveedor.requestImage("dos-colores?00ff00", None, QSize(32, 32))
        assert intacto.pixelColor(16, 8) == QColor(246, 116, 0) and intacto.pixelColor(16, 24) == QColor(255, 255, 255)
        hueco = proveedor.requestImage("no-existe?00ff00", None, QSize(22, 22))
        assert not hueco.isNull() and hueco.width() == 22 and hueco.pixelColor(11, 11).alpha() == 0
        assert consulta.simbolico("trazo-symbolic") and not consulta.simbolico("dos-colores") and not consulta.simbolico("bloque")
        assert consulta.simbolico("no-existe") and consulta.existe("bloque") and not consulta.existe("no-existe")
    finally:
        QIcon.setThemeSearchPaths(rutas); QIcon.setThemeName(nombre)
