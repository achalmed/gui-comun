"""test_edicion.py — las operaciones de texto del editor (gui_comun.edicion), sin Qt.

Cada caso escribe la selección en el propio texto: `|` es el cursor, `«…»` lo elegido.
"""
import pytest

from gui_comun import edicion as ed


def leer(s):
    if "«" in s:
        i = s.index("«")
        s = s.replace("«", "", 1)
        f = s.index("»")
        return s.replace("»", "", 1), i, f
    i = s.index("|")
    return s.replace("|", "", 1), i, i


def pintar(t, i, f):
    return t[:i] + "|" + t[i:] if i == f else t[:i] + "«" + t[i:f] + "»" + t[f:]


@pytest.mark.parametrize("op, arg, antes, despues", [
    ("linea.borrar", "", "uno\nd|os\ntres", "uno\n|tres"),
    ("linea.borrar", "", "uno\ndo|s", "|uno"),
    ("linea.borrar", "", "«uno\ndos\n»tres", "|tres"),
    ("linea.borrar_fin", "", "uno| dos\ntres", "uno|\ntres"),
    ("linea.duplicar", "", "u|no\ndos", "uno\nu|no\ndos"),
    ("linea.duplicar", "", "a «bc» d", "a bc«bc» d"),
    ("linea.subir", "", "uno\nd|os\ntres", "d|os\nuno\ntres"),
    ("linea.bajar", "", "u|no\ndos", "dos\nu|no"),
    ("linea.bajar", "", "«uno\ndos»\ntres\n", "tres\n«uno\ndos»\n"),
    ("linea.unir", "", "uno|  \n   dos\ntres", "uno| dos\ntres"),
    ("lineas.ordenar", "", "«zeta\nÁbaco\nnube\nñandú\nobra»", "«Ábaco\nnube\nñandú\nobra\nzeta»"),
    ("lineas.unicas", "", "«a\n\nb\na\n\n»", "«a\n\nb\n»\n"),
    ("lineas.espacios", "", "a  \nb|\t\n", "a\nb|\n"),
    ("sangrar", "", "«a\n\nb»", "«  a\n\n  b»"),
    ("desangrar", "", "«    a\n\tb»", "«  a\nb»"),
    ("lineas.cortar", "12", "uno dos tres cua|tro cinco", "«uno dos tres\ncuatro cinco»"),
    ("mayusculas", "", "ni|ño y", "«NIÑO» y"),
    ("titulo", "", "«la historia de los andes»", "«La Historia de los Andes»"),
    ("palabra.borrar", "", "uno d|os", "uno |"),
    ("siguiente.elegir", "", "«ab» x ab", "ab x «ab»"),
    ("siguiente.elegir", "", "ab x «ab»", "«ab» x ab"),
    ("par.ir", "", "f|(a(b)c)", "f(a(b)c|)"),
    ("par.elegir", "", "\\frac{a|b}{c}", "\\frac{«ab»}{c}"),
    ("par.elegir", "", "x{«ab»}", "x«{ab}»"),
    ("par.quitar", "", "x{a|b}", "xa|b"),
    ("par.desajuste", "", "|(a] b", "(a«]» b"),
    ("plantilla", "\\emph{%s}", "a «b» c", "a \\emph{b}| c"),
    ("plantilla", "\\emph{%s}", "a | c", "a \\emph{|} c"),
    ("plantilla", "x\n%|\n100%%", "  |", "  x\n  |\n  100%"),
    ("alternar", "**|**", "ho|la", "**«hola»**"),
    ("alternar", "**|**", "**«hola»**", "«hola»"),
    ("abrir_par", "(", "a|", "a(|)"),
    ("abrir_par", "{", "«ab»", "{«ab»}"),
    ("nueva_linea", "", "  a|b", "  a\n  |b"),
])
def test_operacion(op, arg, antes, despues):
    t, i, f = leer(antes)
    r = ed.OPERACIONES[op](t, i, f, arg)
    assert r is not None
    assert pintar(*r) == despues


@pytest.mark.parametrize("op, antes", [("linea.subir", "a|\nb"), ("linea.bajar", "a\nb|"), ("par.desajuste", "|(a)"),
                                       ("abrir_par", "|palabra"), ("lineas.espacios", "a|\nb"), ("par.elegir", "a|b")])
def test_sin_nada_que_hacer(op, antes):
    t, i, f = leer(antes)
    assert ed.OPERACIONES[op](t, i, f, "(") is None


def test_pareja_ignora_los_escapados():
    assert ed.pareja_de(r"{a\}b}", 0) == (0, 5)
    assert ed.pareja_de("(a", 0) == (0, -1)
    assert ed.pareja_de("ab", 1) is None


def test_cambio_minimo_solo_toca_lo_que_cambia():
    assert ed.cambio_minimo("abcdef", "abXdef") == (2, 3, "X")
    assert ed.cambio_minimo("aaa", "aaaa") == (3, 3, "a")
    assert ed.cambio_minimo("ab", "ab") == (2, 2, "")


def test_las_posiciones_son_de_utf16():
    texto = "𝑥 hola"                                   # la 𝑥 ocupa dos unidades en QML
    c = ed.aplicar("mayusculas", texto, 4, 4)
    assert (c["desde"], c["hasta"], c["nuevo"]) == (3, 7, "HOLA")
    assert (c["inicio"], c["fin"], c["cambia"]) == (3, 7, True)


def test_toda_operacion_reconstruye_el_texto():
    """Aplicar el cambio mínimo al texto viejo da el texto nuevo, en cada operación."""
    texto = "  uno (dos) tres  \nÁrbol 𝑥 casa\ncasa\n\nfin"
    for nombre, fn in ed.OPERACIONES.items():
        for i in range(0, len(texto), 3):
            arg = {"alternar": "*|*", "plantilla": "a%s", "abrir_par": "("}.get(nombre, "")
            r = fn(texto, i, i, arg)
            if r is None:
                continue
            a, b, n = ed.cambio_minimo(texto, r[0])
            assert texto[:a] + n + texto[b:] == r[0], nombre
            assert 0 <= r[1] <= r[2] <= len(r[0]), (nombre, i, r[1:])
