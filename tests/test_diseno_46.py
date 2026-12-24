"""4.6, el sistema de diseño de la familia: las medidas con nombre (`GuiComun.Diseno`), los indicadores sin tarjeta
(`Indicador`, `TiraIndicadores`, `TrazoTendencia`), las medidas (`BarraMedida`, `AnilloProgreso`) y la pista con una
acción («Deshacer») en la barra de estado. Se comprueba lo que hacen, no solo que carguen (eso es `test_qml.py`)."""
import json

from conftest import correr_hijo, requiere_kirigami

GUION = r'''
import os, sys, json
os.environ["QT_QPA_PLATFORM"] = "offscreen"
sys.path.insert(0, sys.argv[1])
from gui_comun.qt import QGuiApplication, QQmlApplicationEngine, QObject, Slot, QTimer
from gui_comun.nucleo import RUTA_QML

app = QGuiApplication(sys.argv[:1])
resultado = {}
class Salida(QObject):
    @Slot(str)
    def poner(self, texto):
        resultado.update(json.loads(texto)); app.quit()
salida = Salida()
motor = QQmlApplicationEngine()
motor.addImportPath(str(RUTA_QML))
motor.rootContext().setContextProperty("salida", salida)
errores = []
motor.warnings.connect(lambda avisos: errores.extend(a.toString() for a in avisos))
motor.loadData("""
import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import GuiComun
import GuiComun.Diseno
QQC2.ApplicationWindow {
    id: ventana
    width: 900; height: 600; visible: true
    property alias mensajes: avisos
    property int deshechos: 0
    property string pulsado: ""
    Column {
        anchors.fill: parent
        Mensajes { id: avisos; width: 400; duracionPista: 300; duracionPistaConAccion: 300 }
        TiraIndicadores {
            id: tira; width: 800
            indicadores: [{clave: "libros", valor: "1 284", rotulo: "Libros", detalle: "+12", nivel: "positivo", tendencia: [1, 2, 4], interactiva: true},
                          {clave: "notas", valor: "97", rotulo: "Notas"}, {clave: "disco", valor: "22 GB", rotulo: "Libres"}]
            onPulsado: clave => ventana.pulsado = clave
        }
        TiraIndicadores { id: estrecha; width: Kirigami.Units.gridUnit * 10; indicadores: tira.indicadores }
        BarraMedida { id: medida; width: 200; valor: 0.5; aviso: 0.8; critico: 0.9 }
        BarraMedida { id: fija; width: 200; valor: 0.95; nivel: "positivo"; aviso: 0.8; critico: 0.9 }
        AnilloProgreso { id: anillo; valor: 1.7 }
        TrazoTendencia { id: trazo; valores: [5, 5, 5] }
    }
    footer: BarraEstado { id: barra; resumen: "3 cosas"; contexto: "uno - main" }
    function boton() {
        const pila = [barra]
        while (pila.length) { const o = pila.pop(); if (o.objectName === "accionPista") return o
                              for (let i = 0; i < o.children.length; i++) pila.push(o.children[i]) }
        return null
    }
    Timer {
        interval: 200; running: true
        onTriggered: {
            const r = {}
            r.columnas = tira.columns; r.columnasEstrecha = estrecha.columns
            r.nivelMedio = medida.nivelEfectivo
            medida.valor = 0.85; r.nivelAviso = medida.nivelEfectivo
            medida.valor = 0.93; r.nivelCritico = medida.nivelEfectivo
            r.nivelFijo = fija.nivelEfectivo
            r.anilloFraccion = anillo.fraccion; r.anilloTexto = anillo.textoCentro
            r.trazoPlano = trazo.py(5) === trazo.height / 2
            r.escala = Diseno.fino < Diseno.ajustado && Diseno.ajustado < Diseno.separacion && Diseno.separacion < Diseno.holgado && Diseno.holgado < Diseno.seccion
            r.filas = Diseno.altoFila("compacta") < Diseno.altoFila("normal") && Diseno.altoFila("normal") < Diseno.altoFila("amplia")
            r.nivelDeMedida = [Diseno.nivelDeMedida(0.1, 0.8, 0.9), Diseno.nivelDeMedida(0.8, 0.8, 0.9), Diseno.nivelDeMedida(0.9, 0.8, 0.9)]
            // la pista sin acción: no hay botón
            avisos.mostrarPista("Elige primero un modelo")
            r.botonSinAccion = ventana.boton().visible
            // la pista con acción: el botón aparece con su texto y, al pulsarlo, corre y se retira la pista
            avisos.mostrarPista("3 archivos a la papelera", {texto: "Deshacer", icono: "edit-undo", ejecutar: () => ventana.deshechos++})
            r.pista = barra.textoDerecha
            r.botonConAccion = ventana.boton().visible; r.botonTexto = ventana.boton().text
            ventana.boton().clicked()
            r.deshechos = ventana.deshechos; r.trasPulsar = barra.textoDerecha
            // una acción sin `ejecutar` no es una acción; y la pista con acción también se borra sola
            avisos.mostrarPista("Otra", {texto: "Nada"})
            r.accionVacia = avisos.accionPista === null
            avisos.mostrarPista("Se va sola", {texto: "Deshacer", ejecutar: () => ventana.deshechos++})
            ventana.parcial = r
            fin.start()
        }
    }
    property var parcial: ({})
    Timer {
        id: fin; interval: 700
        onTriggered: salida.poner(JSON.stringify(Object.assign({trasElPlazo: barra.textoDerecha, accionTrasElPlazo: avisos.accionPista === null,
                                                                 deshechosFinal: ventana.deshechos}, ventana.parcial)))
    }
}
""".encode())
if not motor.rootObjects():
    print(json.dumps({"ok": False, "errores": errores})); sys.exit(0)
QTimer.singleShot(6000, app.quit)
app.exec()
print(json.dumps({"ok": True, "errores": errores, "r": resultado}))
'''


@requiere_kirigami
def test_medidas_indicadores_y_pista_con_accion(tmp_path):
    r = correr_hijo(GUION, tmp_path, plazo=60)
    assert r.returncode == 0, r.stderr[-3000:]
    datos = json.loads(r.stdout.strip().splitlines()[-1])
    assert datos["ok"], datos["errores"]
    graves = [e for e in datos["errores"] if "TypeError" in e or "ReferenceError" in e or "is not a type" in e or "Cannot assign" in e]
    assert not graves, "\n".join(graves)
    res = datos["r"]
    # la tira reparte en columnas lo que cabe y baja de renglón cuando no (nunca recorta una cifra)
    assert res["columnas"] == 3 and res["columnasEstrecha"] == 1
    # una medida cambia sola de nivel al pasar sus umbrales; un nivel fijo manda sobre ellos
    assert [res["nivelMedio"], res["nivelAviso"], res["nivelCritico"]] == ["activo", "neutro", "negativo"]
    assert res["nivelFijo"] == "positivo"
    assert res["nivelDeMedida"] == ["activo", "neutro", "negativo"]
    # el anillo acota lo que le dan; una serie plana se dibuja al medio, sin dividir entre cero
    assert res["anilloFraccion"] == 1 and res["anilloTexto"] == "100 %"
    assert res["trazoPlano"]
    # las medidas con nombre forman una escala
    assert res["escala"] and res["filas"]
    # la pista con acción: botón en la barra de estado, corre una vez y retira la pista
    assert res["botonSinAccion"] is False
    assert res["pista"] == "3 archivos a la papelera" and res["botonConAccion"] is True and res["botonTexto"] == "Deshacer"
    assert res["deshechos"] == 1 and res["trasPulsar"] == "uno - main"
    assert res["accionVacia"] is True
    # y se borra sola, con su acción, sin correrla
    assert res["trasElPlazo"] == "uno - main" and res["accionTrasElPlazo"] is True and res["deshechosFinal"] == 1
