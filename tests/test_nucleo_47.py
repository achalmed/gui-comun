"""4.7, la parte de Python: redacción común (`format`), `Tareas.esperar` hasta que no quede ningún hilo, la salida
limpia de `Aplicacion.ejecutar`, la consulta de menús de `Acciones`, las rutas con «~» y la captura con condición."""
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

from conftest import correr_hijo, requiere_binding, requiere_kirigami


def test_rutas_con_la_casa_corta():
    from gui_comun.format import ruta_corta, sin_casa
    casa = "/home/ana"
    assert ruta_corta("/home/ana/Documentos/a b.tex", casa) == "~/Documentos/a b.tex"
    assert ruta_corta("/home/ana", casa) == "~" and ruta_corta("/home/anabel/x", casa) == "/home/anabel/x"
    assert ruta_corta("", casa) == "" and ruta_corta(None, casa) == "" and ruta_corta(Path("/etc/fstab"), casa) == "/etc/fstab"
    assert sin_casa("$ /home/ana/bin/sync.sh --en /home/ana/a --log=/home/ana/l.txt", casa) == "$ ~/bin/sync.sh --en ~/a --log=~/l.txt"
    # no toca otra cuenta, una ruta que solo la contiene ni un texto sin rutas
    assert sin_casa("/home/anabel/x /mnt/home/ana/y cd /home/ana", casa) == "/home/anabel/x /mnt/home/ana/y cd ~"
    assert sin_casa("sin rutas", casa) == "sin rutas" and sin_casa("", casa) == ""
    assert ruta_corta(os.path.expanduser("~/x")) == "~/x"


def test_redaccion_de_fechas_y_plazos():
    from gui_comun import format as f
    ahora = datetime(2026, 12, 24, 12, 0).astimezone()
    assert f.fecha_corta(datetime(2026, 12, 8, 5, 0).astimezone(), ahora) == "mar 8 dic, 05:00"
    assert f.fecha_corta(datetime(2025, 12, 7, 5, 0).astimezone(), ahora) == "dom 7 dic 2025, 05:00"       # otro año: se dice
    assert f.fecha_corta(datetime(2026, 12, 8, 5, 0).astimezone().isoformat(), ahora) == "mar 8 dic, 05:00"
    assert f.fecha_corta(None) == "—" and f.fecha_corta("", vacio="nunca") == "nunca" and f.fecha_corta("ayer") == "ayer"
    assert f.hace(None) == "nunca" and f.hace(ahora - timedelta(seconds=20), ahora) == "hace un momento"
    assert f.hace(ahora - timedelta(minutes=20), ahora) == "hace 20 min" and f.hace(ahora - timedelta(hours=3), ahora) == "hace 3 h"
    assert f.hace(ahora - timedelta(hours=47), ahora) == "hace 47 h" and f.hace(ahora - timedelta(hours=50), ahora) == "hace 2 d"
    assert f.hace(ahora + timedelta(hours=1), ahora) == "hace un momento"
    assert [f.edad_legible(h) for h in (None, 0, 5, 47, 48, 840)] == ["nunca", "hace menos de 1 h", "hace 5 h", "hace 47 h", "hace 2 d", "hace 35 d"]
    assert f.dentro_de(ahora + timedelta(minutes=20), ahora) == "en 20 min" and f.dentro_de(ahora + timedelta(hours=3), ahora) == "en 3 h"
    assert f.dentro_de(ahora + timedelta(days=2, hours=1), ahora) == "en 2 d" and f.dentro_de(ahora - timedelta(hours=1), ahora) == ""
    assert f.dentro_de(None) == "" and f.dentro_de("no es fecha") == ""
    assert [f.plazo_legible(h) for h in (24, 47, 72, 840)] == ["24 h", "47 h", "3 d", "35 d"]
    assert f.calendario_legible("*-*-* 05:00:00") == "cada día a las 05:00"
    assert f.calendario_legible("Sun *-*-* 04:00:00") == "cada domingo a las 04:00"
    assert f.calendario_legible("*-*-1 03:30:00") == "el día 1 de cada mes a las 03:30"
    assert f.calendario_legible("hourly") == "hourly" and f.calendario_legible("") == "sin calendario"


class _HiloFalso:
    """Un hilo de mentira: corre hasta que se le espera; al esperarlo puede «nacer» otro (una tarea encadenada)."""

    def __init__(self, tareas=None, engendra=None, eterno=False):
        self.corriendo, self.tareas, self.engendra, self.eterno = True, tareas, engendra, eterno
        self.cancelado, self.esperas, self.description = False, 0, "falso"

    def isRunning(self):      # noqa: N802
        return self.corriendo

    def wait(self, ms):
        self.esperas += 1
        if self.engendra is not None:
            self.tareas._vivos.append(self.engendra)
            self.engendra = None
        if not self.eterno:
            self.corriendo = False
        else:
            time.sleep(min(ms, 20) / 1000)
        return not self.corriendo

    def cancel(self):
        self.corriendo = False


@requiere_binding
def test_esperar_hasta_que_no_quede_ningun_hilo(app, capsys):
    from gui_comun import tareas as modulo
    from gui_comun.tareas import Tareas
    t = Tareas()
    nieto = _HiloFalso()
    hijo = _HiloFalso(t, engendra=nieto)
    t._vivos.append(_HiloFalso(t, engendra=hijo))
    # el hilo que nace mientras se espera a otro también se espera (antes se miraba la lista una sola vez)
    assert t.esperar(2000) is True and nieto.esperas == 1 and t.vivos() == []
    # uno que no termina: dice que no lo consiguió, a tiempo y nombrándolo; con `cancelar`, se le pide que acabe
    eterno = _HiloFalso(eterno=True)
    t._vivos[:] = [eterno]
    inicio = time.monotonic()
    assert t.esperar(120) is False and 0.1 <= time.monotonic() - inicio < 2
    assert "siguen corriendo" in capsys.readouterr().err
    assert modulo.esperar_todas(500, cancelar=True) is True and eterno.cancelado is True
    t._vivos.clear()


@requiere_binding
def test_esperar_con_hilos_de_verdad(app):
    from gui_comun.tareas import Tareas
    t = Tareas()
    hechos = []
    t.funcion("lenta", lambda **k: time.sleep(0.3) or "fin", al_terminar=hechos.append)
    t.funcion("otra", lambda **k: time.sleep(0.1), silenciosa=True)
    assert len(t.vivos()) == 2 and t.esperar(5000) is True and t.vivos() == []
    app.processEvents()
    assert hechos == ["fin"] and not t.activa


@requiere_binding
def test_la_orden_de_un_proceso_y_el_recurso_de_un_error_con_la_casa_corta(app):
    from gui_comun.errores import Errores
    from gui_comun.tareas import Tareas
    casa = os.path.expanduser("~")
    errores = Errores()
    t = Tareas(errores=errores)
    lineas = []
    t.linea.connect(lambda texto, nivel: lineas.append((nivel, texto)))
    t.proceso("falla", ["/bin/sh", "-c", "exit 3", casa + "/proyecto/a.tex"], cwd=casa)
    assert lineas[0] == ("cmd", "$ /bin/sh -c exit 3 ~/proyecto/a.tex")
    fin = time.time() + 10
    while t.activa and time.time() < fin:
        app.processEvents(); time.sleep(0.01)
    error = errores.actual
    # lo que se enseña lleva «~»; lo que se abre o se copia (`recurso`) sigue entero
    assert error["recurso"] == casa and error["recursoTexto"] == "~"
    assert "$ /bin/sh -c exit 3 ~/proyecto/a.tex" in error["detalle"] and casa not in error["detalle"]
    otro = errores.presentar("No se pudo leer", recurso="/etc/fstab")
    assert otro["recurso"] == otro["recursoTexto"] == "/etc/fstab"
    assert "~/x" in errores.desde_proceso("Falló", ["/bin/cat", casa + "/x"], 1)["detalle"]


@requiere_binding
def test_que_acciones_estan_en_los_menus(app):
    from gui_comun.acciones import Acciones
    a = Acciones()
    for n in ("a.uno", "a.dos", "a.tres", "a.suelta"):
        a.registrar(n, n, marcable=n == "a.dos")
    a.definir_menus([("&Archivo", ["a.uno", "|", ("Más", ["a.dos", "a.uno"])]), ("&Ver", ["a.tres"])])
    assert a.en_menus() == ["a.uno", "a.dos", "a.tres"] and a.sin_menu() == ["a.suelta"]
    assert a.enMenu("a.dos") is True and a.enMenu("a.suelta") is False and a.enMenu("no.existe") is False
    # `marcar` es un Slot: QML lo llama (`acciones.marcar("a.dos", true)`); aquí, por el sistema de metaobjetos
    from gui_comun.qt import QMetaObject
    assert a.metaObject().indexOfMethod("marcar(QString,bool)") >= 0
    a.marcar("a.dos", True); a.marcar("no.existe", True)
    assert a["a.dos"].marcada is True


def test_entorno_de_captura_conserva_las_caches_caras(tmp_path, monkeypatch):
    from gui_comun.galeria import captura
    cuenta = tmp_path / "cuenta"
    (cuenta / ".texlive2024" / "texmf-var").mkdir(parents=True)
    (cuenta / ".texlive2025" / "texmf-var").mkdir(parents=True)
    monkeypatch.setattr(captura, "casa_del_usuario", lambda: cuenta)
    base = {"HOME": str(cuenta), "XDG_CONFIG_HOME": str(tmp_path / "config-usuario"), "PATH": os.environ.get("PATH", "")}
    # con la casa de la cuenta: matplotlib a su caché real (XDG_CACHE_HOME es temporal); TEXMFVAR no hace falta
    env = captura.entorno_de_captura(tmp_path / "cap", base=base)
    assert env["MPLCONFIGDIR"] == str(cuenta / ".cache" / "matplotlib") and "TEXMFVAR" not in env and env["HOME"] == str(cuenta)
    assert env["XDG_DATA_DIRS"].split(":")[0] == str(cuenta / ".local" / "share")
    # con la casa temporal: luaotfload sigue usando la base de fuentes del usuario (la más reciente)
    env = captura.entorno_de_captura(tmp_path / "cap", base=base, casa=tmp_path / "casa")
    assert env["HOME"] == str(tmp_path / "casa") and (tmp_path / "casa").is_dir()
    assert env["TEXMFVAR"] == str(cuenta / ".texlive2025" / "texmf-var")
    # también si `HOME` ya llega cambiada; y lo que el entorno ya fija se respeta
    env = captura.entorno_de_captura(tmp_path / "cap", base=dict(base, HOME=str(tmp_path / "otra"), TEXMFVAR="/x", MPLCONFIGDIR="/y"))
    assert env["TEXMFVAR"] == "/x" and env["MPLCONFIGDIR"] == "/y"
    env = captura.entorno_de_captura(tmp_path / "cap", base=dict(base, HOME=str(tmp_path / "otra")))
    assert env["TEXMFVAR"].endswith(".texlive2025/texmf-var")
    assert base["HOME"] == str(cuenta)                     # no toca el entorno de quien llama


GUION_SALIDA = r'''
import sys, os, time, json
sys.path.insert(0, sys.argv[1])
from gui_comun.nucleo import Aplicacion
from gui_comun.tareas import Tareas
app = Aplicacion("gui-comun-prueba", "Prueba")
tareas = Tareas()
app.exponer("tareas", tareas)
ruta = os.path.join(os.environ["PRUEBA_TMP"], "Salida.qml")
open(ruta, "w").write("import QtQuick\nWindow { visible: true; width: 300; height: 200 }\n")
tareas.funcion("sorda", lambda **k: time.sleep(1.2), silenciosa=True)        # no atiende a cancelar: hay que esperarla
inicio = time.monotonic()
codigo = app.ejecutar(ruta, humo=True)
print(json.dumps({"codigo": codigo, "espero": time.monotonic() - inicio, "vivos": len(tareas.vivos())}))
'''


@requiere_kirigami
def test_salir_con_un_hilo_vivo_no_aborta(tmp_path):
    """`Aplicacion.ejecutar` espera a los hilos de las tareas tras cerrar: antes, con uno vivo, Qt abortaba al
    destruirlo («QThread: Destroyed while thread is still running», código 250 o SIGABRT)."""
    r = correr_hijo(GUION_SALIDA, tmp_path)
    assert r.returncode == 0, (r.returncode, r.stderr[-2000:])
    assert "Destroyed while thread is still running" not in r.stderr
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    assert datos["codigo"] == 0 and datos["vivos"] == 0 and datos["espero"] >= 1.0


GUION_CAPTURA = r'''
import sys, os, time, json
sys.path.insert(0, sys.argv[1])
from gui_comun.nucleo import Aplicacion
from gui_comun.qt import QCursor, QTimer
app = Aplicacion("gui-comun-prueba", "Prueba")
tmp = os.environ["PRUEBA_TMP"]
ruta = os.path.join(tmp, "Captura.qml")
open(ruta, "w").write("import QtQuick\nWindow { visible: true; width: 400; height: 300; color: 'white' }\n")
estado = {"listo": False, "avisos": []}
QTimer.singleShot(900, lambda: estado.update(listo=True))
inicio = time.monotonic()
def segunda(ruta_png, a_tiempo):
    estado["avisos"].append([os.path.basename(ruta_png), a_tiempo, round(time.monotonic() - inicio, 2)])
    v = app.ventana(); p = QCursor.pos(); o = v.mapToGlobal(v.contentItem().mapToScene(v.contentItem().boundingRect().topLeft()).toPoint())
    estado["puntero"] = [p.x() - v.x(), p.y() - v.y(), v.width(), v.height()]
    # la segunda: una condición que nunca se cumple; captura al acabar el plazo y lo dice
    app.capturar(os.path.join(tmp, "b.png"), espera_ms=50, cuando=lambda: False, plazo_ms=300, repintar=False,
                 al_capturar=lambda r, t: estado["avisos"].append([os.path.basename(r), t, 0]))
app.capturar(os.path.join(tmp, "a.png"), espera_ms=100, salir=False, cuando=lambda: estado["listo"], al_capturar=segunda)
app.cargar(ruta)
QTimer.singleShot(8000, app.app.quit)
app.app.exec(); app.cerrar()
print(json.dumps({"avisos": estado["avisos"], "puntero": estado.get("puntero"), "a": os.path.getsize(os.path.join(tmp, "a.png")),
                  "b": os.path.getsize(os.path.join(tmp, "b.png")), "ancho": 400}))
'''


@requiere_kirigami
def test_capturar_espera_a_una_condicion(tmp_path):
    r = correr_hijo(GUION_CAPTURA, tmp_path)
    assert r.returncode == 0, r.stderr[-2000:]
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    (a, a_tiempo, cuando), (b, b_tiempo, _) = datos["avisos"]
    # la primera no se hizo a los 100 ms sino cuando la condición se cumplió; la segunda, al vencer su plazo
    assert a == "a.png" and a_tiempo is True and cuando >= 0.85 and b == "b.png" and b_tiempo is False
    assert datos["a"] > 100 and datos["b"] > 100 and "no esperó más" in r.stderr
    # el puntero, apartado del primer menú: abajo y al centro de la ventana
    x, y, ancho, alto = datos["puntero"]
    assert abs(x - ancho // 2) <= 2 and y >= alto - 10
