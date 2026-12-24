"""apoyo_47.py — lo que comparten las pruebas de 4.7: correr un trozo de QML en una ventana de `Aplicacion` (con
`aplicacionStudio`, sin pantalla) y recoger lo que mida, si hace falta con un esquema de color propio de la prueba.

    r = medir(tmp_path, 'BarraMedida { id: b; valor: 0.4 }', 'r.nivel = b.nivelEfectivo')
    r = medir(tmp_path, ..., esquema=esquema(tmp_path, "oscuro", acento=(226, 37, 41)))
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from conftest import PYTHON_SISTEMA, REPO, entorno_hijo

GUION = r'''
import os, sys, json
sys.path.insert(0, sys.argv[1])
from gui_comun.nucleo import Aplicacion
from gui_comun.acciones import Acciones
from gui_comun.consola import Consola
from gui_comun.tareas import Tareas
from gui_comun.qt import QObject, Property, Slot, QTimer
app = Aplicacion("gui-comun-prueba", "Prueba", version="0")
if os.environ.get("GUI_COMUN_TEMA_ICONOS"):
    from gui_comun.qt import QIcon
    QIcon.setThemeSearchPaths([os.environ["GUI_COMUN_RUTA_ICONOS"]] + QIcon.themeSearchPaths())
    QIcon.setThemeName(os.environ["GUI_COMUN_TEMA_ICONOS"])
resultado = {}
class Salida(QObject):
    @Property(str, constant=True)
    def casa(self):
        return os.path.expanduser("~")

    @Slot(str)
    def poner(self, texto):
        resultado.update(json.loads(texto)); app.app.quit()
salida = Salida()
acciones = Acciones(); acciones.estandar("Prueba")
acciones.registrar("a.uno", "&Uno", "list-add", "F5", "G")
acciones.definir_menus([("&Archivo", ["a.uno", "|", "app.salir"]), ("&Ver", ["ventana.navegacion", "ventana.detalles", "ventana.inferior"])])
consola = Consola(); tareas = Tareas(consola)
for n, o in (("salida", salida), ("acciones", acciones), ("consola", consola), ("tareas", tareas)): app.exponer(n, o)
errores = []
app.motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
ruta = os.path.join(os.environ["PRUEBA_TMP"], "Medir.qml")
ok = app.cargar(ruta)
QTimer.singleShot(int(sys.argv[2]), app.app.quit)
if ok:
    app.app.exec()
app.cerrar()
print(json.dumps({"ok": ok, "errores": errores, "r": resultado}))
'''

PLANTILLA = """import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun
import GuiComun.Diseno
%(raiz)s {
    id: ventana
    readonly property string casa: salida.casa
    width: %(ancho)d; height: %(alto)d; visible: true
%(cuerpo)s
    Timer {
        interval: %(espera)d; running: true
        onTriggered: { const r = {}; %(medida)s; salida.poner(JSON.stringify(r)) }
    }
}
"""

GRAVES = ("TypeError", "ReferenceError", "is not a type", "Cannot assign", "Unable to assign", "non-existent property")


def esquema(tmp_path: Path, nombre: str, *, fondo, texto, acento, negativo=(218, 68, 83)) -> Path:
    """Un `.colors` de KDE mínimo, de la prueba: fondo, texto, acento (la selección) y el color de los errores."""
    def c(t):
        return ",".join(str(x) for x in t)
    grupos = []
    for grupo in ("View", "Window", "Button", "Tooltip", "Complementary", "Header", "Selection"):
        seleccion = grupo == "Selection"
        grupos.append(f"[Colors:{grupo}]\nBackgroundNormal={c(acento if seleccion else fondo)}\nBackgroundAlternate={c(acento if seleccion else fondo)}\n"
                      f"ForegroundNormal={c((255, 255, 255) if seleccion else texto)}\nForegroundInactive=128,128,128\n"
                      f"ForegroundActive={c(acento)}\nForegroundLink={c(acento)}\nForegroundVisited={c(acento)}\n"
                      f"ForegroundNegative={c(negativo)}\nForegroundNeutral=246,116,0\nForegroundPositive=39,174,96\n"
                      f"DecorationFocus={c(acento)}\nDecorationHover={c(acento)}\n")
    ruta = tmp_path / f"{nombre}.colors"
    ruta.write_text(f"[General]\nName={nombre}\n" + "".join(grupos), encoding="utf-8")
    return ruta


CLARO = dict(fondo=(255, 255, 255), texto=(36, 36, 36), acento=(49, 91, 239))
OSCURO = dict(fondo=(36, 36, 36), texto=(252, 252, 252), acento=(61, 174, 233))
OSCURO_ROJO = dict(fondo=(36, 36, 36), texto=(252, 252, 252), acento=(226, 37, 41))


def medir(tmp_path: Path, cuerpo: str, medida: str, *, raiz: str = "QQC2.ApplicationWindow", ancho: int = 900, alto: int = 600,
          espera: int = 300, esquema: Path | None = None, plazo: int = 60, sin_avisos: bool = True,
          entorno: dict | None = None) -> dict:
    """Carga `cuerpo` dentro de una ventana, espera, corre `medida` (JavaScript que llena `r`) y devuelve `r`.
    Con `esquema`, la ventana se ve con ese `.colors` (el tema de plataforma de KDE, sin tocar el del usuario)."""
    env = entorno_hijo(tmp_path)
    if esquema is not None:
        from gui_comun.galeria.captura import entorno_de_captura
        env = entorno_de_captura(tmp_path / "captura", esquema=esquema, base=env)
        env["PRUEBA_TMP"] = str(tmp_path)
    env.update(entorno or {})
    (tmp_path / "Medir.qml").write_text(PLANTILLA % dict(raiz=raiz, ancho=ancho, alto=alto, cuerpo=cuerpo, espera=espera, medida=medida),
                                       encoding="utf-8")
    r = subprocess.run([PYTHON_SISTEMA, "-c", GUION, str(REPO), str(espera + 8000)], env=env, capture_output=True, text=True, timeout=plazo)
    assert r.returncode == 0, r.stderr[-3000:]
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    assert datos["ok"], r.stderr[-3000:]
    if sin_avisos:
        graves = [e for e in datos["errores"] if any(g in e for g in GRAVES)]
        assert not graves, "\n".join(graves)
    assert datos["r"], "la medida no llegó a correr\n" + "\n".join(datos["errores"]) + r.stderr[-2000:]
    datos["r"]["_avisos"] = datos["errores"]
    datos["r"]["_stderr"] = r.stderr
    return datos["r"]
