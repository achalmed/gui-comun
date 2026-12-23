"""gui_comun/fragmentos.py — los fragmentos del usuario: trozos de texto con nombre, disparador y sitio del cursor (4.5).

Lo que TeXstudio llama macros (las de texto; las de código no: un fragmento nunca ejecuta nada). Cada uno es {nombre,
disparador, texto, grupo}: el texto es una plantilla de `gui_comun.edicion` (`%s` lo elegido, `%|` el cursor) y el
disparador, la palabra que se expande con Tab. El studio trae los suyos (`incluidos`, no se editan: se copian) y los del
usuario viven en QSettings; uno del usuario con el mismo disparador manda.
"""

from __future__ import annotations

import json
import re

from gui_comun.qt import QObject, QSettings, Property, Signal, Slot

_DISPARADOR = re.compile(r"[^\W_][\w:.\-]*$")


def limpiar(f: dict) -> dict:
    return {"nombre": str(f.get("nombre", "")).strip(), "disparador": str(f.get("disparador", "")).strip(),
            "texto": str(f.get("texto", "")), "grupo": str(f.get("grupo", "")).strip()}


class Fragmentos(QObject):
    cambiado = Signal()

    def __init__(self, incluidos: list[dict] | None = None, ajustes: QSettings | None = None, parent=None):
        super().__init__(parent)
        self._incluidos = [limpiar(f) for f in incluidos or []]
        self._s = ajustes if ajustes is not None else QSettings()

    def propios(self) -> list[dict]:
        try:
            v = json.loads(self._s.value("fragmentos/propios", "[]") or "[]")
            return [limpiar(f) for f in v if isinstance(f, dict)]
        except (TypeError, ValueError):
            return []

    def todos(self) -> list[dict]:
        propios = self.propios()
        pisados = {f["disparador"] for f in propios if f["disparador"]}
        return ([dict(f, propio=True, indice=i) for i, f in enumerate(propios)]
                + [dict(f, propio=False, indice=-1) for f in self._incluidos if f["disparador"] not in pisados or not f["disparador"]])

    lista = Property("QVariantList", todos, notify=cambiado)

    def _guardar(self, propios: list[dict]) -> None:
        self._s.setValue("fragmentos/propios", json.dumps(propios, ensure_ascii=False))
        self.cambiado.emit()

    @Slot(int, "QVariantMap", result=str)
    def guardar(self, indice: int, fragmento: dict) -> str:
        """Cambia el fragmento propio `indice` o, con −1, añade uno. Devuelve "" o qué falta."""
        f = limpiar(fragmento)
        propios = self.propios()
        if not f["nombre"]:
            return "Ponle un nombre."
        if not f["texto"].strip():
            return "Falta el texto que escribe."
        if f["disparador"] and not _DISPARADOR.fullmatch(f["disparador"]):
            return "El disparador es una sola palabra (letras, números, «:», «.» o «-»)."
        if f["disparador"] and any(p["disparador"] == f["disparador"] and i != indice for i, p in enumerate(propios)):
            return f"Otro fragmento tuyo ya usa el disparador «{f['disparador']}»."
        if 0 <= indice < len(propios):
            propios[indice] = f
        else:
            propios.append(f)
        self._guardar(propios)
        return ""

    @Slot(int)
    def quitar(self, indice: int) -> None:
        propios = self.propios()
        if 0 <= indice < len(propios):
            del propios[indice]
            self._guardar(propios)

    def expandir(self, texto: str, i: int, f: int, _arg: str = ""):
        """Operación de `edicion` (Tab): si lo que hay antes del cursor es un disparador, escribe su fragmento."""
        from gui_comun.edicion import plantilla
        if i != f:
            return None
        a = texto.rfind("\n", 0, i) + 1
        m = _DISPARADOR.search(texto[a:i])
        if not m:
            return None
        for x in self.todos():
            if x["disparador"] and x["disparador"] == m.group(0):
                k = a + m.start()
                return plantilla(texto[:k] + texto[i:], k, k, x["texto"])
        return None
