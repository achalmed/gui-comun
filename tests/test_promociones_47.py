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
    r.tintaSobreGris = hex(EstiloSeleccion.sobreAcento(Kirigami.Theme.highlightColor, "#ffffff", "#656565"))
    r.fondoMarco = hex(marco.fondo)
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
    if rojo:      # 4.7.1: el fondo de la ventana, no el gris del botón
        assert r["tintaSobreGris"] == r["fondoMarco"] != "#656565"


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


OPCIONES = """
    Column {
        OpcionColor { id: soloIcono; icon.name: "view-list-details"; descripcion: "Anillos"; elegida: true }
        OpcionColor { id: conTexto; text: "Cita"; descripcion: "Marcar como cita" }
        SelectorSegmentado {
            id: selector; soloIconos: true; actual: "a"
            opciones: [{clave: "a", texto: "Resumen", icono: "view-list-details", contador: 3}, {clave: "b", texto: "Cambios"},
                       {clave: "c", icono: "view-list-tree", descripcion: "Árbol"}]
        }
        BotonCierre { id: cierre; text: "Soltar la selección" }
        QQC2.ToolButton { id: nativo; icon.name: "list-add"; display: QQC2.AbstractButton.IconOnly }
    }
    function opciones() { const o = [], fila = selector.children[0]; for (let i = 0; i < fila.children.length; i++) { const h = fila.children[i]; if (h.elegida !== undefined) o.push(h) }; return o }
"""
MEDIDA_OPCIONES = """
    r.soloIcono = soloIcono.Accessible.name; r.conTexto = conTexto.Accessible.name
    const o = opciones()
    r.nombres = o.map(x => x.Accessible.name); r.soloIconos = o.map(x => x.display === QQC2.AbstractButton.IconOnly)
    r.anchos = o.map(x => x.width)
    r.fondoPropio = cierre.background.text === undefined; r.cierre = [cierre.width, cierre.height]; r.nativo = [nativo.width, nativo.height]
    r.nombreCierre = cierre.Accessible.name
"""


@requiere_kirigami
def test_opciones_solo_con_icono_y_boton_de_cierre(tmp_path):
    r = medir(tmp_path, OPCIONES, MEDIDA_OPCIONES)
    # una opción sin texto se anuncia con su descripción; con texto, con su texto
    assert r["soloIcono"] == "Anillos, elegida" and r["conTexto"] == "Cita"
    assert r["nombres"] == ["Resumen, 3, elegida", "Cambios", "Árbol"]
    # soloIconos: las que traen icono quedan en su icono (más estrechas que la que conserva su texto)
    assert r["soloIconos"] == [True, False, True] and r["anchos"][0] < r["anchos"][1]
    # el botón de cierre: su fondo ya no es el del estilo (que escribía el texto bajo la X) y mide como un botón de icono
    assert r["fondoPropio"] and r["nombreCierre"] == "Soltar la selección"
    assert abs(r["cierre"][0] - r["nativo"][0]) <= 2 and abs(r["cierre"][1] - r["nativo"][1]) <= 2


@requiere_kirigami
def test_opcion_avisa_si_el_icono_no_es_simbolico(tmp_path):
    """Con un tema de la prueba: un bloque macizo no se enmascara y lo dice por consola; un trazo, sí y en silencio."""
    tema = tmp_path / "datos" / "icons" / "prueba47"
    (tema / "32x32" / "actions").mkdir(parents=True)
    (tema / "index.theme").write_text("[Icon Theme]\nName=prueba47\nInherits=hicolor\nDirectories=32x32/actions\n\n[32x32/actions]\nSize=32\nType=Scalable\nMinSize=8\nMaxSize=256\n", encoding="utf-8")
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32"><rect x="%d" y="%d" width="%d" height="%d" fill="#232629"/></svg>'
    (tema / "32x32" / "actions" / "bloque47.svg").write_text(svg % (1, 1, 30, 30), encoding="utf-8")
    (tema / "32x32" / "actions" / "trazo47-symbolic.svg").write_text(svg % (6, 14, 20, 4), encoding="utf-8")
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "kdeglobals").write_text("[Icons]\nTheme=prueba47\n", encoding="utf-8")      # con el motor de iconos de KDE
    cuerpo = """
    OpcionColor { id: bloque; icon.name: "bloque47"; descripcion: "Laboratorio" }
    OpcionColor { id: trazo; icon.name: "trazo47-symbolic"; descripcion: "Lista" }
"""
    r = medir(tmp_path, cuerpo, 'r.bloque = bloque.iconoSimbolico; r.trazo = trazo.iconoSimbolico; r.existe = aplicacionStudio.iconos.existe("bloque47")',
              entorno={"XDG_DATA_DIRS": f"{tmp_path / 'datos'}:/usr/share", "GUI_COMUN_TEMA_ICONOS": "prueba47",
                       "GUI_COMUN_RUTA_ICONOS": str(tmp_path / "datos" / "icons")})
    if not r["existe"]:
        pytest.skip("el tema de iconos de la prueba no se pudo activar")
    assert r["bloque"] is False and r["trazo"] is True
    assert "bloque47" in r["_stderr"] and "no es simbólico" in r["_stderr"] and "trazo47" not in r["_stderr"]


NAVEGACION = """
    property var elegidas: []
    property string vista: "paquetes"
    PanelNavegacion {
        id: enlazado; asignarActual: false; actual: ventana.vista; height: 300
        secciones: [{titulo: "Áreas", filas: [{nombre: "paquetes", texto: "Paquetes", icono: "folder", contador: 18},
                                              {nombre: "seguridad", texto: "Seguridad", icono: "folder", contador: 3, estado: "negativo"},
                                              {nombre: "cambios", texto: "Cambios", icono: "folder", contador: "al día", estado: "positivo", estadoTexto: "sin cambios", iconoEstado: ""}]}]
        onElegida: nombre => ventana.elegidas.push(nombre)
    }
    PanelNavegacion { id: clasico; x: 300; height: 300; actual: "paquetes"; secciones: enlazado.secciones }
    function filas(panel) {
        const salida = [], pila = [panel]
        while (pila.length) { const o = pila.pop(); if (o.estadoTexto !== undefined && o.modelData) salida.push(o)
                              const hijos = o.children || []; for (let i = 0; i < hijos.length; i++) pila.push(hijos[i]) }
        return salida.sort((a, b) => a.y - b.y)
    }
    function hijo(raiz, nombre) {
        const pila = [raiz]
        while (pila.length) { const o = pila.pop(); if (o.objectName === nombre) return o
                              const hijos = o.children || []; for (let i = 0; i < hijos.length; i++) pila.push(hijos[i]) }
        return null
    }
"""
MEDIDA_NAVEGACION = """
    const f = filas(enlazado)
    r.nombres = f.map(x => x.Accessible.name)
    r.colores = f.map(x => Qt.colorEqual(hijo(x, "contadorFila").color, Kirigami.Theme.disabledTextColor))
    r.negativo = Qt.colorEqual(hijo(f[1], "contadorFila").color, enlazado.colorEstado("negativo"))
    r.iconos = f.map(x => hijo(x, "iconoEstado").visible)
    f[1].clicked(); r.trasPulsar = enlazado.actual; r.elegidas = ventana.elegidas
    ventana.vista = "cambios"; r.sigueEnlazado = enlazado.actual
    const g = filas(clasico); g[1].clicked(); r.clasico = clasico.actual
"""


@requiere_kirigami
def test_navegacion_con_estado_y_sin_asignar_actual(tmp_path):
    r = medir(tmp_path, NAVEGACION, MEDIDA_NAVEGACION)
    # el contador de una fila con estado lleva el color de su nivel y un icono; sin estado, el tenue de siempre
    assert r["colores"] == [True, False, False] and r["negativo"]
    assert r["iconos"] == [False, True, False]            # la tercera pidió no llevar icono
    assert r["nombres"] == ["Paquetes, 18", "Seguridad, 3, problema", "Cambios, al día, sin cambios"]
    # asignarActual: false → pulsar avisa pero no mueve `actual`, y el enlace de quien lo usa sigue vivo
    assert r["trasPulsar"] == "paquetes" and r["elegidas"] == ["seguridad"] and r["sigueEnlazado"] == "cambios"
    assert r["clasico"] == "seguridad"                    # por omisión, como siempre


ESTUDIO = """
    acciones: studio.acciones; tareas: studio.tareas; consola: studio.consola
    claveAjustes: "prueba47"
    navegacion: Item {}
    centro: Item {}
    detalles: Item { id: panelDetalles }
    inferior: Item {}
    mostrarInferior: true
    estadoExtra: QQC2.ToolButton { id: problemas; objectName: "problemas"; text: "2 problemas" }
    resumen: "12 páginas"
    property var pasos: ({})
"""
MEDIDA_ESTUDIO = """
    r.estrecha = ventana.estrecha
    r.alArrancar = [ventana.mostrarDetalles, ventana.cajonDetallesAbierto, ventana.detallesAlAncho]
    r.marcaAlArrancar = studio.acciones.accion("ventana.detalles").marcada
    ventana.mostrarDetalles = true
    r.pedido = [ventana.mostrarDetalles, ventana.cajonDetallesAbierto, ventana.detallesAlAncho]
    ventana.mostrarDetalles = false
    ventana.anchoEstrecho = 700                  // la ventana «se ensancha»: 800 ya no es estrecha
    r.alEnsanchar = [ventana.estrecha, ventana.mostrarDetalles]
    ventana.mostrarDetalles = false; r.recordado = ventana.detallesAlAncho; ventana.mostrarDetalles = true
    ventana.anchoEstrecho = 900
    r.alEstrechar = [ventana.estrecha, ventana.mostrarDetalles, ventana.cajonDetallesAbierto, ventana.detallesAlAncho]
    r.inferior = ventana.inferiorVisible
    ventana.inferiorDisponible = false
    r.inferiorOculto = [ventana.inferiorVisible, ventana.mostrarInferior, studio.acciones.accion("ventana.inferior").habilitada]
    ventana.inferiorDisponible = true
    r.inferiorVuelve = [ventana.inferiorVisible, studio.acciones.accion("ventana.inferior").habilitada]
    r.extra = ventana.footer.conExtra; r.botonEnBarra = problemas.parent.objectName
"""


@requiere_kirigami
def test_ventana_studio_estrecha_y_panel_inferior_por_vista(tmp_path):
    r = medir(tmp_path, ESTUDIO, MEDIDA_ESTUDIO, raiz="VentanaStudio", ancho=800, espera=600)
    # estrecha: el cajón de detalles arranca cerrado, sin olvidar que con la ventana ancha el panel se ve
    assert r["estrecha"] and r["alArrancar"] == [False, False, True] and r["marcaAlArrancar"] is False
    # pedirlo lo abre (y no cambia lo recordado para la ventana ancha)
    assert r["pedido"] == [True, True, True]
    # al ensanchar vuelve el panel; lo que se elija ancho es lo que se recuerda; al estrechar de nuevo, cerrado
    assert r["alEnsanchar"] == [False, True] and r["recordado"] is False
    assert r["alEstrechar"] == [True, False, False, True]
    # el panel inferior por vista: no disponible, se oculta y su acción se apaga, sin perder lo elegido
    assert r["inferior"] is True and r["inferiorOculto"] == [False, True, False] and r["inferiorVuelve"] == [True, True]
    # el hueco de la barra de estado
    assert r["extra"] is True and r["botonEnBarra"] == "extraBarra"


PIEZAS = """
    property var llamadas: []
    property var copiadas: []
    QtObject {
        id: falso
        property bool hayDolphin: false
        function abrirConAplicacion(r) { ventana.llamadas.push("abrir " + r); return true }
        function abrirCarpeta(r) { ventana.llamadas.push("carpeta " + r); return true }
        function mostrarEnDolphin(r) { ventana.llamadas.push("mostrar " + r); return true }
        function copiarTexto(t) { ventana.llamadas.push("copiar " + t); return true }
    }
    Column {
        width: 600
        EtiquetaRuta { id: ruta; width: 120; prefijo: "en "; ruta: casa + "/proyectos/tesis/capitulos/introduccion.tex" }
        EtiquetaRuta { id: ajena; ruta: "/etc/fstab" }
        EtiquetaRuta { id: sinRuta }
        GridLayout { columns: 2; EtiquetaCampo { id: campo; text: "Severidad" } QQC2.Label { text: "alta" } }
        DatoCampo { id: dato; width: 300; rotulo: "Editorial"; valor: "Siglo XXI" }
        DatoCampo { id: sinDato; width: 300; rotulo: "Año"; vacio: "—" }
        DatoCampo { id: conHijo; width: 300; rotulo: "Estado"; EtiquetaNivel { id: nivelHijo; text: "verificada"; nivel: "positivo" } }
    }
    MenuDeRuta {
        id: menu; escritorio: falso
        onCopiada: r => ventana.copiadas.push(r)
        QQC2.MenuItem { text: "Usar como carpeta de análisis" }
    }
    MenuDeRuta { id: real }
"""
MEDIDA_PIEZAS = """
    r.corta = ruta.corta; r.texto = ruta.text; r.nombre = ruta.Accessible.name === "en " + ruta.ruta; r.cortada = ruta.truncated
    r.elide = ruta.elide === Text.ElideLeft; r.ajena = ajena.text; r.vacia = sinRuta.text
    r.tenue = campo.color.toString() === Diseno.textoTenue.toString()
    r.dato = dato.Accessible.name; r.sinDato = sinDato.Accessible.name; r.hijo = nivelHijo.parent.parent === conHijo
    r.ordenes = []; for (let i = 0; i < menu.count; i++) { const e = menu.itemAt(i); if (e && e.text) r.ordenes.push(e.text) }
    menu.ruta = "/tmp/a.txt"; menu.abrir(); menu.mostrar(); menu.copiar()
    menu.carpeta = true; menu.abrir()
    r.llamadas = ventana.llamadas; r.copiadas = ventana.copiadas
    r.sinRuta = [real.posible, real.copiar()]
    real.ruta = "/tmp/gui-comun-47.txt"; r.copiaReal = real.copiar(); r.cortaPython = aplicacionStudio.escritorio.rutaCorta(ruta.ruta)
"""


@requiere_kirigami
def test_ruta_campo_y_menu_de_ruta(tmp_path):
    r = medir(tmp_path, PIEZAS, MEDIDA_PIEZAS)
    # la ruta: «~» por la carpeta de inicio, cortada por el principio, entera para el lector de pantalla
    assert r["corta"] == "~/proyectos/tesis/capitulos/introduccion.tex" and r["texto"] == "en " + r["corta"]
    assert r["nombre"] and r["cortada"] and r["elide"] and r["ajena"] == "/etc/fstab" and r["vacia"] == ""
    assert r["cortaPython"] == r["corta"]
    # el par rótulo–valor
    assert r["tenue"] and r["dato"] == "Editorial: Siglo XXI" and r["sinDato"] == "Año: —" and r["hijo"]
    # el menú: tres órdenes por el Escritorio y, al final, las del studio
    assert r["ordenes"] == ["Abrir con su aplicación", "Mostrar en su carpeta", "Copiar la ruta", "Usar como carpeta de análisis"]
    assert r["llamadas"] == ["abrir /tmp/a.txt", "mostrar /tmp/a.txt", "copiar /tmp/a.txt", "carpeta /tmp/a.txt"]
    assert r["copiadas"] == ["/tmp/a.txt"] and r["sinRuta"] == [False, False] and r["copiaReal"] is True
