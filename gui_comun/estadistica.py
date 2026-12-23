"""gui_comun/estadistica.py — el análisis de un texto: cuentas, frecuencias, repeticiones y tiempo de lectura (4.5; sin Qt).

Como «Analizar texto» y «Buscar repeticiones» de TeXstudio. Recibe el texto ya limpio de marcado (cada studio sabe
quitar el suyo) y no opina: cuenta. Las palabras vacías del español (y las del inglés más comunes) no entran en las
frecuencias.
"""

from __future__ import annotations

import re
from collections import Counter

_PALABRA = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*")
_ORACION = re.compile(r"[^.!?…]+[.!?…]*")
PALABRAS_POR_MINUTO = 220
VACIAS = set("""
a al algo ante antes aquel aquella aquellas aquellos así aún aunque bajo bien cada casi como con contra cual cuales cuando cuyo cuya de del
desde donde dos durante e el él ella ellas ellos en entre era eran es esa esas ese eso esos esta está están estas este esto estos fue
fueron ha han hasta hay la las le les lo los más me mi mientras muy nada ni no nos nosotros o otra otras otro otros para pero poco por
porque pues que qué se sea sean según ser si sí sido sin sino sobre solo sólo son su sus también tan tanto te tiene tienen toda todas todo
todos tras tu un una unas uno unos y ya yo the of and to in is that for on with as by an be are this from it or at
""".split())


def analizar(texto: str, minimo_letras: int = 1, tope: int = 40) -> dict:
    """{palabras, distintas, caracteres, caracteres_sin_espacios, oraciones, parrafos, por_oracion, minutos, densidad,
    frecuentes: [{palabra, veces, porcentaje}], frases: [{frase, veces}], largas: [{texto, palabras}]}"""
    palabras = _PALABRA.findall(texto)
    n = len(palabras)
    bajas = [p.casefold() for p in palabras]
    parrafos = [p for p in re.split(r"\n\s*\n", texto) if _PALABRA.search(p)]
    oraciones = []
    for p in parrafos:
        # «1.5», «p. ej.» y las abreviaturas de una letra no terminan una oración
        plano = re.sub(r"(?<=\d)[.](?=\d)|(?<=\b[^\W\d_])[.]|(?<=\bej)[.]|(?<=\betc)[.](?=\s+[a-zñáéíóú])", "", " ".join(p.split()))
        oraciones += [o.strip() for o in _ORACION.findall(plano) if _PALABRA.search(o)]
    cuenta = Counter(p for p in bajas if p not in VACIAS and len(p) >= max(3, minimo_letras))
    frases = Counter()
    for k in (3, 4):
        for i in range(n - k + 1):
            g = bajas[i:i + k]
            if g[0] not in VACIAS and g[-1] not in VACIAS:
                frases[" ".join(g)] += 1
    largas = sorted(({"texto": o, "palabras": len(_PALABRA.findall(o))} for o in oraciones), key=lambda x: -x["palabras"])
    return {"palabras": n, "distintas": len(set(bajas)), "caracteres": len(texto), "caracteres_sin_espacios": len(re.sub(r"\s", "", texto)),
            "oraciones": len(oraciones), "parrafos": len(parrafos), "por_oracion": round(n / len(oraciones), 1) if oraciones else 0,
            "minutos": max(1, round(n / PALABRAS_POR_MINUTO)) if n else 0, "densidad": round(100 * len(set(bajas)) / n) if n else 0,
            "frecuentes": [{"palabra": p, "veces": v, "porcentaje": round(100 * v / n, 1)} for p, v in cuenta.most_common(tope)],
            "frases": [{"frase": f, "veces": v} for f, v in frases.most_common(tope) if v > 1],
            "largas": largas[:10]}


def repeticiones(texto: str, distancia: int = 25, minimo_letras: int = 4) -> list[dict]:
    """Las palabras que se repiten a menos de `distancia` palabras, y las dobles seguidas («de de») de cualquier largo:
    [{palabra, inicio, fin, linea, a, doble}] con índices del texto recibido (que debe conservar las posiciones)."""
    ultimas: dict[str, tuple[int, int]] = {}
    salida = []
    linea, visto = 1, 0
    for k, m in enumerate(_PALABRA.finditer(texto)):
        linea += texto.count("\n", visto, m.start())
        visto = m.start()
        p = m.group(0).casefold()
        if p in ultimas:
            antes, fin = ultimas[p]
            doble = antes == k - 1 and texto[fin:m.start()].strip() == "" and texto.count("\n", fin, m.start()) < 2
            if doble or (k - antes <= distancia and len(p) >= minimo_letras and p not in VACIAS):
                salida.append({"palabra": m.group(0), "inicio": m.start(), "fin": m.end(), "linea": linea, "a": k - antes, "doble": doble})
        ultimas[p] = (k, m.end())
    return salida
