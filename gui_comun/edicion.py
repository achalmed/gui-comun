"""gui_comun/edicion.py — las operaciones de texto de un editor de código, como funciones puras (4.5; sin Qt).

Lo que un editor como Kate o TeXstudio hace con las líneas, las palabras y los pares: borrar, duplicar, mover, ordenar y
unir líneas, mayúsculas, sangría, cortar a un ancho, plantillas con el sitio del cursor, ir a la pareja, autocierre.
Cada operación es `f(texto, inicio, fin, arg) -> (texto, inicio, fin) | None`: recibe el texto entero y la selección
(índices de Python; sin selección, `inicio == fin`) y devuelve el texto y la selección nuevos; `None` si no hay nada
que hacer. `aplicar()` lo reduce al cambio mínimo, en posiciones de UTF-16 (las de QML), para que el editor lo aplique
en un solo paso de deshacer.

    cambio = aplicar("linea.duplicar", texto, 12, 12)       # {desde, hasta, nuevo, inicio, fin} o None
    OPERACIONES["mio.algo"] = mi_operacion                  # mejor: ControladorEditor.registrarOperaciones({...})

Una plantilla (`plantilla`) lleva `%s` donde va lo elegido y `%|` donde queda el cursor; `%%` es un «%».
"""

from __future__ import annotations

import re
import textwrap
from typing import Callable

Resultado = tuple[str, int, int]
Operacion = Callable[[str, int, int, str], "Resultado | None"]

PARES = {"(": ")", "[": "]", "{": "}"}
_CIERRES = {v: k for k, v in PARES.items()}
SANGRIA = "  "
_PALABRA = re.compile(r"\w+")


# ---------------------------------------------------------------- utilidades
def lineas_de(texto: str, i: int, f: int) -> tuple[int, int]:
    """El tramo [a, b) de las líneas completas que toca la selección, sin el salto final de la última. Una selección que
    acaba al principio de una línea no la incluye (como Kate)."""
    if f > i and texto[f - 1] == "\n":
        f -= 1
    a = texto.rfind("\n", 0, i) + 1
    b = texto.find("\n", f)
    return a, len(texto) if b < 0 else b


def _con_lineas(texto: str, i: int, f: int, fn: Callable[[list[str]], list[str]]) -> Resultado | None:
    """Cambia las líneas de la selección por `fn(líneas)` y deja elegido el resultado."""
    a, b = lineas_de(texto, i, f)
    viejo = texto[a:b]
    nuevo = "\n".join(fn(viejo.split("\n")))
    if nuevo == viejo:
        return None
    return texto[:a] + nuevo + texto[b:], a, a + len(nuevo)


def palabra_en(texto: str, i: int) -> tuple[int, int]:
    """La palabra que toca la posición (`i`, `i` si no hay ninguna)."""
    a = b = i
    while a > 0 and (texto[a - 1].isalnum() or texto[a - 1] == "_"):
        a -= 1
    while b < len(texto) and (texto[b].isalnum() or texto[b] == "_"):
        b += 1
    return a, b


# ------------------------------------------------------------------ líneas
def linea_borrar(t, i, f, arg=""):
    a, b = lineas_de(t, i, f)
    if b < len(t):
        b += 1
    elif a > 0:
        a -= 1
    if a == b:
        return None
    nuevo = t[:a] + t[b:]
    pos = min(a, len(nuevo))
    if b == len(t) and a > 0:                              # se borró la última: el cursor, al inicio de la que queda
        pos = nuevo.rfind("\n") + 1
    return nuevo, pos, pos


def linea_borrar_hasta_fin(t, i, f, arg=""):
    b = t.find("\n", i)
    b = len(t) if b < 0 else b
    return None if b == i else (t[:i] + t[b:], i, i)


def linea_duplicar(t, i, f, arg=""):
    """Sin selección o con varias líneas, las líneas; con un trozo de una línea, ese trozo detrás."""
    if f > i and "\n" not in t[i:f]:
        return t[:f] + t[i:f] + t[f:], f, f + (f - i)
    a, b = lineas_de(t, i, f)
    bloque = t[a:b]
    return t[:b] + "\n" + bloque + t[b:], i + len(bloque) + 1, f + len(bloque) + 1


def linea_subir(t, i, f, arg=""):
    a, b = lineas_de(t, i, f)
    if a == 0:
        return None
    c = t.rfind("\n", 0, a - 1) + 1
    previa, d = t[c:a - 1], a - c
    return t[:c] + t[a:b] + "\n" + previa + t[b:], i - d, f - d


def linea_bajar(t, i, f, arg=""):
    a, b = lineas_de(t, i, f)
    if b == len(t):
        return None
    c = t.find("\n", b + 1)
    c = len(t) if c < 0 else c
    siguiente = t[b + 1:c]
    d = len(siguiente) + 1
    nuevo = t[:a] + siguiente + "\n" + t[a:b] + t[c:]
    return nuevo, min(i + d, len(nuevo)), min(f + d, len(nuevo))


def linea_unir(t, i, f, arg=""):
    a, b = lineas_de(t, i, f)
    if "\n" not in t[a:b]:                                 # una sola línea: con la siguiente
        c = t.find("\n", b + 1)
        if b == len(t):
            return None
        b = len(t) if c < 0 else c
    partes = t[a:b].split("\n")
    cabeza = partes[0].rstrip()
    unido = " ".join([cabeza] + [p.strip() for p in partes[1:] if p.strip()])
    return t[:a] + unido + t[b:], a + len(cabeza), a + len(cabeza)


def _clave_orden(s: str):
    import unicodedata
    plano = unicodedata.normalize("NFD", s.casefold().replace("ñ", "n\uffff"))
    return "".join(c for c in plano if not unicodedata.combining(c))


def lineas_ordenar(t, i, f, arg=""):
    """Por orden alfabético del español (sin mirar tildes ni mayúsculas); `arg="desc"`, al revés."""
    return _con_lineas(t, i, f, lambda l: sorted(l, key=_clave_orden, reverse=arg == "desc"))


def lineas_unicas(t, i, f, arg=""):
    """Quita las líneas repetidas (deja la primera; las vacías no cuentan). Sin selección, de todo el archivo."""
    if i == f:
        i, f = 0, len(t)

    def fn(lineas):
        vistas, salida = set(), []
        for l in lineas:
            if l.strip() and l in vistas:
                continue
            vistas.add(l)
            salida.append(l)
        return salida
    return _con_lineas(t, i, f, fn)


def espacios_finales(t, i, f, arg=""):
    """Quita los espacios sobrantes al final de cada línea (sin selección, en todo el archivo)."""
    if i != f:
        return _con_lineas(t, i, f, lambda l: [x.rstrip() for x in l])
    nuevo = re.sub(r"[ \t]+(?=\n|$)", "", t)
    if nuevo == t:
        return None
    pos = min(len(re.sub(r"[ \t]+(?=\n)", "", t[:i])), len(nuevo))
    return nuevo, pos, pos


def sangrar(t, i, f, arg=""):
    return _con_lineas(t, i, f, lambda l: [SANGRIA + x if x.strip() else x for x in l])


def desangrar(t, i, f, arg=""):
    return _con_lineas(t, i, f, lambda l: [re.sub(r"^(\t| {1,%d})" % len(SANGRIA), "", x) for x in l])


def lineas_cortar(t, i, f, arg="100"):
    """Corta los párrafos elegidos (o el del cursor) a `arg` columnas con saltos de verdad, conservando su sangría."""
    ancho = int(arg or 100)
    if i == f:                                              # el párrafo del cursor
        a = t.rfind("\n\n", 0, i)
        b = t.find("\n\n", i)
        i, f = (0 if a < 0 else a + 2), (len(t) if b < 0 else b)
    a, b = lineas_de(t, i, f)
    salida = []
    for parrafo in re.split(r"(\n[ \t]*\n)", t[a:b]):
        if not parrafo.strip():
            salida.append(parrafo)
            continue
        s = re.match(r"[ \t]*", parrafo).group(0)
        salida.append(textwrap.fill(" ".join(parrafo.split()), ancho, initial_indent=s, subsequent_indent=s,
                                    break_long_words=False, break_on_hyphens=False))
    nuevo = "".join(salida)
    return None if nuevo == t[a:b] else (t[:a] + nuevo + t[b:], a, a + len(nuevo))


# ----------------------------------------------------------- palabras y selección
def _caja(fn):
    def op(t, i, f, arg=""):
        if i == f:
            i, f = palabra_en(t, i)
        nuevo = fn(t[i:f])
        return None if nuevo == t[i:f] else (t[:i] + nuevo + t[f:], i, i + len(nuevo))
    return op


_MENORES = set("a al ante con de del desde e el en entre la las lo los o para por que se sin sobre su sus u un una y".split())


def _titulo(s: str) -> str:
    """Mayúscula inicial en cada palabra salvo las menores (artículos, preposiciones), nunca la primera."""
    n = 0

    def cambia(m):
        nonlocal n
        n += 1
        p = m.group(0)
        return p.lower() if n > 1 and p.lower() in _MENORES else p[0].upper() + p[1:]
    return _PALABRA.sub(cambia, s)


def seleccionar_palabra(t, i, f, arg=""):
    a, b = palabra_en(t, i)
    return None if a == b else (t, a, b)


def seleccionar_linea(t, i, f, arg=""):
    a, b = lineas_de(t, i, f)
    return t, a, min(b + 1, len(t))


def seleccionar_parrafo(t, i, f, arg=""):
    a, b = t.rfind("\n\n", 0, i), t.find("\n\n", f)
    return t, (0 if a < 0 else a + 2), (len(t) if b < 0 else b)


def seleccionar_siguiente(t, i, f, arg=""):
    """La siguiente aparición de lo elegido (sin selección, elige la palabra); da la vuelta al final."""
    if i == f:
        return seleccionar_palabra(t, i, f)
    s = t[i:f]
    p = t.find(s, f)
    if p < 0:
        p = t.find(s)
    return None if p == i else (t, p, p + len(s))


def palabra_borrar(t, i, f, arg=""):
    if i != f:
        return t[:i] + t[f:], i, i
    a, b = palabra_en(t, i)
    return None if a == b else (t[:a] + t[b:], a, a)


# ------------------------------------------------------------------- pares
def _escapado(t: str, p: int) -> bool:
    n = 0
    while p - n - 1 >= 0 and t[p - n - 1] == "\\":
        n += 1
    return n % 2 == 1


def pareja_de(t: str, pos: int) -> tuple[int, int] | None:
    """El par del delimitador que toca el cursor (el de su derecha o el de su izquierda): (posición, su pareja o −1)."""
    for p in (pos, pos - 1):
        if not 0 <= p < len(t) or _escapado(t, p):
            continue
        c = t[p]
        if c in PARES:
            abre, cierra, paso, rango = c, PARES[c], 1, range(p, len(t))
        elif c in _CIERRES:
            abre, cierra, paso, rango = c, _CIERRES[c], -1, range(p, -1, -1)
        else:
            continue
        n = 0
        for q in rango:
            if t[q] == abre and not _escapado(t, q):
                n += 1
            elif t[q] == cierra and not _escapado(t, q):
                n -= 1
                if n == 0:
                    return p, q
        return p, -1
    return None


def _contenedor(t: str, i: int, f: int) -> tuple[int, int] | None:
    """El par más cercano que encierra la selección: (posición del que abre, la del que cierra)."""
    pila = []
    for p in range(i - 1, -1, -1):
        c = t[p]
        if c in _CIERRES and not _escapado(t, p):
            pila.append(_CIERRES[c])
        elif c in PARES and not _escapado(t, p):
            if pila and pila[-1] == c:
                pila.pop()
            elif not pila:
                par = pareja_de(t, p)
                if par and par[0] == p and par[1] >= f:
                    return par
    return None


def par_ir(t, i, f, arg=""):
    par = pareja_de(t, i)
    if par is None:
        par = _contenedor(t, i, f)
        return None if par is None else (t, par[0], par[0])
    return None if par[1] < 0 else (t, par[1], par[1])


def par_seleccionar(t, i, f, arg=""):
    """Lo que hay dentro del par que encierra al cursor; con `arg="fuera"` o si ya estaba elegido, con sus delimitadores."""
    par = _contenedor(t, i, f)
    if par is None:
        return None
    a, b = par
    if arg != "fuera" and (i, f) != (a + 1, b):
        return t, a + 1, b
    return t, a, b + 1


def par_quitar(t, i, f, arg=""):
    par = _contenedor(t, i, f)
    if par is None:
        return None
    a, b = par
    return t[:a] + t[a + 1:b] + t[b + 1:], i - 1, f - 1


def par_desajuste(t, i, f, arg=""):
    """El primer delimitador sin pareja del archivo (o `None` si todos casan)."""
    pila = []
    for p, c in enumerate(t):
        if c in PARES and not _escapado(t, p):
            pila.append(p)
        elif c in _CIERRES and not _escapado(t, p):
            if pila and t[pila[-1]] == _CIERRES[c]:
                pila.pop()
            else:
                return t, p, p + 1
    return (t, pila[0], pila[0] + 1) if pila else None


# ---------------------------------------------------------------- escribir
def plantilla(t, i, f, arg=""):
    """Escribe `arg` en lugar de la selección: `%s` es lo elegido, `%|` el cursor (sin él, al final o, si hay `%s` y no
    había nada elegido, en su sitio), `%%` un «%». Las líneas siguientes toman la sangría de la línea del cursor."""
    elegido = t[i:f]
    a = t.rfind("\n", 0, i) + 1
    sangria = re.match(r"[ \t]*", t[a:i]).group(0)
    salida, cursor, hueco = [], -1, -1
    largo = 0
    for parte in re.split(r"(%s|%\||%%|\n)", arg):
        if parte == "%s":
            hueco, parte = largo, elegido
        elif parte == "%|":
            cursor, parte = largo, ""
        elif parte == "%%":
            parte = "%"
        elif parte == "\n":
            parte = "\n" + sangria
        salida.append(parte)
        largo += len(parte)
    escrito = "".join(salida)
    if cursor < 0:
        cursor = hueco if hueco >= 0 and not elegido else largo
    return t[:i] + escrito + t[f:], i + cursor, i + cursor


def alternar_envoltura(t, i, f, arg="**|**"):
    """Envuelve lo elegido (o la palabra) entre `abre|cierra`, o quita la envoltura si ya la tiene."""
    abre, cierra = arg.split("|", 1)
    if i == f:
        a, b = palabra_en(t, i)
        if a != b:
            i, f = a, b
    la, lc = len(abre), len(cierra)
    if t[max(0, i - la):i] == abre and t[f:f + lc] == cierra:
        return t[:i - la] + t[i:f] + t[f + lc:], i - la, f - la
    s = t[i:f]
    if len(s) >= la + lc and s.startswith(abre) and s.endswith(cierra):
        s = s[la:len(s) - lc]
        return t[:i] + s + t[f:], i, i + len(s)
    return t[:i] + abre + s + cierra + t[f:], i + la, i + la + len(s)


def abrir_par(t, i, f, arg="("):
    """Al teclear un delimitador: con selección la encierra; sin ella, escribe también el cierre si lo que sigue es un
    espacio, un cierre o el final (nunca pegado a una palabra) y no hay una barra invertida delante."""
    cierra = PARES.get(arg, arg)
    if i != f:
        return t[:i] + arg + t[i:f] + cierra + t[f:], i + 1, f + 1
    sigue = t[i:i + 1]
    if _escapado(t, i) or (sigue and not sigue.isspace() and sigue not in ")]}$,.;:"):
        return None
    return t[:i] + arg + cierra + t[i:], i + 1, i + 1


def nueva_linea(t, i, f, arg=""):
    """Intro conservando la sangría de la línea."""
    a = t.rfind("\n", 0, i) + 1
    sangria = re.match(r"[ \t]*", t[a:i]).group(0)
    return t[:i] + "\n" + sangria + t[f:], i + 1 + len(sangria), i + 1 + len(sangria)


OPERACIONES: dict[str, Operacion] = {
    "linea.borrar": linea_borrar, "linea.borrar_fin": linea_borrar_hasta_fin, "linea.duplicar": linea_duplicar,
    "linea.subir": linea_subir, "linea.bajar": linea_bajar, "linea.unir": linea_unir, "lineas.ordenar": lineas_ordenar,
    "lineas.unicas": lineas_unicas, "lineas.cortar": lineas_cortar, "lineas.espacios": espacios_finales,
    "sangrar": sangrar, "desangrar": desangrar, "mayusculas": _caja(str.upper), "minusculas": _caja(str.lower),
    "titulo": _caja(_titulo), "palabra.elegir": seleccionar_palabra, "palabra.borrar": palabra_borrar,
    "linea.elegir": seleccionar_linea, "parrafo.elegir": seleccionar_parrafo, "siguiente.elegir": seleccionar_siguiente,
    "par.ir": par_ir, "par.elegir": par_seleccionar, "par.quitar": par_quitar, "par.desajuste": par_desajuste,
    "plantilla": plantilla, "alternar": alternar_envoltura, "abrir_par": abrir_par, "nueva_linea": nueva_linea,
}


# ------------------------------------------------------------ el cambio mínimo
def _u16(s: str) -> int:
    return len(s) + sum(1 for c in s if ord(c) > 0xFFFF)


def _de_u16(texto: str, pos: int) -> int:
    """Una posición de QML (UTF-16) → índice de Python."""
    if texto.isascii() or _u16(texto) == len(texto):
        return min(pos, len(texto))
    n = 0
    for k, c in enumerate(texto):
        if n >= pos:
            return k
        n += 2 if ord(c) > 0xFFFF else 1
    return len(texto)


def cambio_minimo(viejo: str, nuevo: str) -> tuple[int, int, str]:
    """(desde, hasta, texto): lo único que hay que sustituir en `viejo` para tener `nuevo`."""
    from os.path import commonprefix
    a = len(commonprefix((viejo, nuevo)))
    tope = min(len(viejo), len(nuevo)) - a
    b = len(commonprefix((viejo[len(viejo) - tope:][::-1], nuevo[len(nuevo) - tope:][::-1]))) if tope else 0
    return a, len(viejo) - b, nuevo[a:len(nuevo) - b]


def aplicar(operacion: str | Operacion, texto: str, inicio: int, fin: int, arg: str = "",
            operaciones: dict[str, Operacion] | None = None) -> dict | None:
    """Corre una operación con la selección en UTF-16 y devuelve {desde, hasta, nuevo, inicio, fin, cambia} en UTF-16;
    `None` si la operación no tiene nada que hacer. Una operación desconocida es un `KeyError`."""
    fn = operacion if callable(operacion) else (operaciones or OPERACIONES)[operacion]
    r = fn(texto, _de_u16(texto, min(inicio, fin)), _de_u16(texto, max(inicio, fin)), arg)
    if r is None:
        return None
    nuevo, si, sf = r
    si, sf = max(0, min(si, len(nuevo))), max(0, min(sf, len(nuevo)))
    a, b, trozo = cambio_minimo(texto, nuevo)
    return {"desde": _u16(texto[:a]), "hasta": _u16(texto[:b]), "nuevo": trozo, "inicio": _u16(nuevo[:si]),
            "fin": _u16(nuevo[:sf]), "cambia": nuevo != texto}
