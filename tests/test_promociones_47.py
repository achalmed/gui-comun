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
