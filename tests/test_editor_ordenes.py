"""test_editor_ordenes.py — el editor común con teclas de verdad (4.5): operaciones en un solo deshacer, autocierre,
sangría, marcadores, atrás y adelante, y los módulos sin interfaz (búsqueda, fragmentos, comprobación, símbolos)."""
import json

import pytest

from conftest import correr_hijo, requiere_kirigami

GUION = r'''
import os, sys, json
sys.path.insert(0, sys.argv[1])
from gui_comun.nucleo import Aplicacion
from gui_comun.acciones import Acciones
from gui_comun.acciones_edicion import registrar_edicion
from gui_comun.editor import ControladorEditor
from gui_comun.fragmentos import Fragmentos
from gui_comun.qt import QObject, QTimer, Signal, Slot, QGuiApplication
from PySide6.QtCore import QMetaObject, Q_RETURN_ARG, Q_ARG, Qt
from PySide6.QtCore import QEventLoop, QEvent
from PySide6.QtGui import QKeyEvent
class QTest:                                         # el Qt del sistema no trae QtTest: los eventos, a mano
    @staticmethod
    def qWait(ms):
        b = QEventLoop(); QTimer.singleShot(ms, b.quit); b.exec()
    @staticmethod
    def keyClick(ventana, tecla, mod=Qt.KeyboardModifier.NoModifier):
        letra = tecla if isinstance(tecla, str) else {Qt.Key.Key_Return: "\r", Qt.Key.Key_Tab: "\t", Qt.Key.Key_Backspace: "\b"}.get(tecla, "")
        k = tecla if not isinstance(tecla, str) else Qt.Key(ord(tecla.upper()))
        for tipo in (QEvent.Type.KeyPress, QEvent.Type.KeyRelease):
            QGuiApplication.sendEvent(ventana, QKeyEvent(tipo, k, mod, letra))
app = Aplicacion("gui-comun-prueba", "Prueba", version="0")
class Interfaz(QObject):
    pedir = Signal(str, "QVariantMap")
interfaz = Interfaz()
editor = ControladorEditor()
acciones = Acciones()
acciones.estandar("Prueba")
menu = registrar_edicion(acciones, interfaz.pedir.emit)
acciones.definir_menus([("&Editar", menu.elementos)])
menu.habilitar(acciones, True)
fragmentos = Fragmentos([{"nombre": "Hola", "disparador": "hh", "texto": "hola %| fin"}])
editor.registrarOperaciones({"fragmento.expandir": fragmentos.expandir})
for n, o in dict(editor=editor, interfaz=interfaz, acciones=acciones, fragmentos=fragmentos).items(): app.exponer(n, o)
tmp = os.environ["PRUEBA_TMP"]
dos = [os.path.join(tmp, n) for n in ("uno.txt", "dos.txt")]
for d in dos: open(d, "w").write("a\nb\nc\nd\ne\nf\ng\nh\ni\nj\nk\nl\n")
ruta = os.path.join(tmp, "Ordenes.qml")
open(ruta, "w").write("""import QtQuick
import QtQuick.Layouts
import GuiComun
Window {
    id: v
    visible: true; width: 600; height: 400
    property var e: espacio.editorActual
    Item {
        id: espacio
        anchors.fill: parent
        readonly property var editorActual: studio.editor.indiceActual >= 0 ? rep.itemAt(studio.editor.indiceActual) : null
        function editorDe(r) { for (let i = 0; i < rep.count; i++) if (rep.itemAt(i).ruta === r) return rep.itemAt(i); return null }
        function abrir(r, l) { studio.editor.abrir(r); if (l) editorDe(r).irALinea(l, 0) }
        StackLayout {
            anchors.fill: parent
            currentIndex: studio.editor.indiceActual
            Repeater {
                id: rep
                model: studio.editor.abiertos
                delegate: EditorTexto {
                    required property var model
                    controlador: studio.editor; ruta: model.ruta; definicion: ""
                    autocierre: true; autosangria: true; resaltarLinea: true; resaltarPareja: true; conMarcadores: true; cierresExtra: "$"
                    avisos: ({"2": "error"})
                    Component.onCompleted: cargar()
                }
            }
        }
    }
    OrdenesEditor { id: o; espacio: espacio; controlador: studio.editor; fragmentos: studio.fragmentos }
    Connections { target: studio.interfaz; function onPedir(n, d) { o.atender(n, d) } }
    function abrir(r) { espacio.abrir(r, 0); e.area.forceActiveFocus() }
    function poner(t, i, f) { e.area.text = t; e.area.select(i, f); e.recalcular(); e.area.forceActiveFocus() }
    function estado() { return JSON.stringify([e.area.text, e.area.selectionStart, e.area.selectionEnd]) }
    function linea() { return e.lineaActual }
    function deshacer() { e.area.undo() }
}
""")
errores = []
app.motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
assert app.cargar(ruta)
raiz = app._raiz
def q(f, *a): return QMetaObject.invokeMethod(raiz, f, Q_RETURN_ARG("QVariant"), *[Q_ARG("QVariant", x) for x in a])
def espera(ms=60): QTest.qWait(ms)
def teclas(texto):
    for c in texto: QTest.keyClick(raiz, c)
r = {}
def estado(): return json.loads(q("estado"))
def correr():
    q("abrir", dos[0]); espera(200)
    raiz.requestActivate(); espera(100)
    q("poner", "uno\ndos\n", 1, 1); acciones.accion("editar.linea_duplicar").disparar(); r["duplicar"] = estado(); q("deshacer"); r["deshecho"] = estado()[0]
    q("poner", "", 0, 0); teclas("(a"); r["cierra"] = estado(); teclas(")"); r["salta"] = estado()
    q("poner", "x", 0, 1); teclas("$"); r["encierra"] = estado()
    q("poner", "", 0, 0); teclas("{"); QTest.keyClick(raiz, Qt.Key.Key_Backspace); r["borra_par"] = estado()
    q("poner", "  a", 3, 3); QTest.keyClick(raiz, Qt.Key.Key_Return); r["sangria"] = estado()
    q("poner", "hh", 2, 2); QTest.keyClick(raiz, Qt.Key.Key_Tab); r["expande"] = estado()
    q("poner", "a\nb", 0, 3); QTest.keyClick(raiz, Qt.Key.Key_Tab); r["tab"] = estado()[0]
    QTest.keyClick(raiz, Qt.Key.Key_Backtab, Qt.KeyboardModifier.ShiftModifier); r["backtab"] = estado()[0]
    q("poner", "a\nb\nc\nd\n", 4, 4); espera(200); acciones.accion("editar.marcador").disparar(); r["marcador"] = editor.marcadoresDe(dos[0])
    q("poner", "a\nb\nc\nd\n", 0, 0); QTest.keyClick(raiz, Qt.Key.Key_Return); espera(400); r["marcador_corrido"] = editor.marcadoresDe(dos[0])
    q("abrir", dos[1]); espera(200); acciones.accion("editar.marcador_siguiente").disparar(); espera(200); r["al_marcador"] = [os.path.basename(editor.actual), q("linea")]
    interfaz.pedir.emit("operar_en", {"rutas": dos, "op": "reemplazar", "arg": json.dumps({"patron": "b", "reemplazo": "BB"})}); espera(200)
    r["en_varios"] = sorted(os.path.basename(x) for x in editor.modificados)
    r["disco"] = open(dos[1]).read()[:4]
    for n in menu.nombres:
        acciones.accion(n).disparar(); espera(5)
    r["conflictos"] = acciones.conflictos()
    app.app.quit()
QTimer.singleShot(300, correr)
app.app.exec()
editor.soltar(); app.cerrar()
print(json.dumps({"errores": errores, **r}))
'''


@requiere_kirigami
def test_el_editor_con_teclas(tmp_path):
    p = correr_hijo(GUION, tmp_path, plazo=120)
    assert p.returncode == 0, p.stderr[-3000:]
    r = json.loads(p.stdout.strip().splitlines()[-1])
    assert not [e for e in r["errores"] if "Error" in e], r["errores"]
    assert r["duplicar"][0] == "uno\nuno\ndos\n" and r["deshecho"] == "uno\ndos\n"
    assert r["cierra"] == ["(a)", 2, 2] and r["salta"] == ["(a)", 3, 3]
    assert r["encierra"][0] == "$x$" and r["borra_par"][0] == ""
    assert r["sangria"] == ["  a\n  ", 6, 6]
    assert r["expande"] == ["hola  fin", 5, 5]
    assert r["tab"] == "  a\n  b" and r["backtab"] == "a\nb"
    assert r["marcador"] == [3] and r["marcador_corrido"] == [4]
    assert r["al_marcador"] == ["uno.txt", 4]
    assert r["en_varios"] == ["dos.txt", "uno.txt"] and r["disco"] == "a\nb\n"      # nada escrito
    assert r["conflictos"] == {}


# ------------------------------------------------------------------ sin interfaz
def test_reemplazar_todo_es_una_operacion():
    from gui_comun.edicion import aplicar
    from gui_comun.editor import reemplazar_todo
    r = aplicar(reemplazar_todo, "𝑎 uno dos uno", 14, 14, json.dumps({"patron": "uno", "reemplazo": "1"}))
    assert r["nuevo"] == "1 dos 1" and r["desde"] == 3
    assert reemplazar_todo("a1", 0, 0, json.dumps({"patron": r"(\w)1", "reemplazo": r"\1", "regex": True}))[0] == "a"
    assert reemplazar_todo("a", 0, 0, json.dumps({"patron": "z", "reemplazo": ""})) is None


def test_buscar_en_varios_archivos(tmp_path):
    from gui_comun.busqueda import buscar_en
    (tmp_path / "a.tex").write_text("uno\nhola uno\n")
    (tmp_path / "b.tex").write_text("en disco")
    archivos = [(str(tmp_path / "a.tex"), "a"), (str(tmp_path / "b.tex"), "b"), (str(tmp_path / "no.tex"), "no")]
    filas, recortado = buscar_en(archivos, "UNO", abiertos={str(tmp_path / "b.tex"): "ahora uno"})
    assert [(f["archivo"], f["linea"], f["columna"]) for f in filas] == [("a", 1, 1), ("a", 2, 6), ("b", 1, 7)] and not recortado
    assert buscar_en(archivos, "uno", tope=1)[1]


@pytest.fixture
def ajustes(tmp_path):
    from gui_comun.qt import QSettings
    return QSettings(str(tmp_path / "a.ini"), QSettings.Format.IniFormat)


def test_fragmentos_propios_mandan_y_se_validan(ajustes):
    from gui_comun.fragmentos import Fragmentos
    f = Fragmentos([{"nombre": "Fig", "disparador": "fig", "texto": "A%|"}], ajustes)
    assert f.expandir("x fig", 5, 5)[0] == "x A"
    assert f.guardar(-1, {"nombre": "", "texto": "x"}) and f.guardar(-1, {"nombre": "a", "disparador": "dos p", "texto": "x"})
    assert f.guardar(-1, {"nombre": "Mía", "disparador": "fig", "texto": "B"}) == ""
    assert f.expandir("fig", 3, 3)[0] == "B" and len(f.todos()) == 1
    f.quitar(0)
    assert f.expandir("fig", 3, 3)[0] == "A" and f.expandir("nada", 4, 4) is None


def test_comprobacion_ordena_y_resume():
    from gui_comun.comprobacion import Comprobacion
    c = Comprobacion(lambda r, t: [{"nivel": "aviso", "titulo": "b", "linea": 5}, {"nivel": "error", "titulo": "a", "linea": 2},
                                   {"nivel": "aviso", "titulo": "c", "linea": 2}])
    c.revisar("/x/a.tex", "")
    assert c.total == 3 and c.errores == 1 and c.lineas == {"2": "error", "5": "aviso"}
    assert (c.vecina(2, 1), c.vecina(5, 1), c.vecina(2, -1), c.lineaDe(0)) == (5, 2, 5, 2)
    falla = Comprobacion(lambda r, t: 1 / 0)
    falla.revisar("/x", "")
    assert falla.total == 0


def test_simbolos_busca_en_espanol(ajustes):
    from gui_comun.simbolos import CATALOGO, Simbolos, buscar
    assert len(CATALOGO) > 250 and all(s["glifo"] and s["orden"] for s in CATALOGO)
    assert any(s["orden"].startswith("\\in") for s in buscar("pertenece", ""))
    s = Simbolos()
    assert len(s.categorias) == 10


def test_repeticiones_y_cuentas():
    from gui_comun.estadistica import analizar, repeticiones
    r = analizar("Uno dos tres. Cuatro cinco.\n\nSeis.")
    assert (r["palabras"], r["oraciones"], r["parrafos"]) == (6, 3, 2)
    assert any(x["doble"] for x in repeticiones("la casa de de campo"))
