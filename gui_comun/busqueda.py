"""gui_comun/busqueda.py — buscar un texto en varios archivos (los del proyecto) y agrupar los resultados (4.5).

`buscar_en(archivos, …)` es la función sin Qt; `BusquedaArchivos`, el controlador de `PanelBusqueda`. Solo lee. El
texto sin guardar del editor manda sobre el del disco (`abiertos`). Reemplazar en todos no se hace aquí: el studio abre
cada archivo en su editor y aplica ahí la operación `reemplazar`, sin guardar: se ve, se deshace y se guarda con Ctrl+S.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Callable

from gui_comun.editor import _utf16, compilar_patron
from gui_comun.modelos import ModeloLista
from gui_comun.qt import QObject, Property, Signal, Slot

ROLES = ("ruta", "archivo", "linea", "columna", "antes", "hallado", "despues", "desde", "hasta")
TOPE = 2000
MAX_BYTES = 4_000_000


def buscar_en(archivos: list[tuple[str, str]], patron: str, regex: bool = False, mayusculas: bool = False, palabra: bool = False,
              abiertos: dict[str, str] | None = None, tope: int = TOPE) -> tuple[list[dict], bool]:
    """(filas, recortado) de `archivos` = [(ruta, nombre visible)]; `desde`/`hasta` en UTF-16, como en el editor."""
    if not patron:
        return [], False
    r = compilar_patron(patron, regex, mayusculas, palabra)
    abiertos = abiertos or {}
    filas: list[dict] = []
    for ruta, nombre in archivos:
        texto = abiertos.get(ruta)
        if texto is None:
            try:
                p = Path(ruta)
                if p.stat().st_size > MAX_BYTES:
                    continue
                texto = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
            except OSError:
                continue
        hallados = [m for m in r.finditer(texto) if m.end() > m.start()]
        pos = _utf16(texto, [x for m in hallados for x in (m.start(), m.end())])
        linea, visto = 1, 0
        for k, m in enumerate(hallados):
            linea += texto.count("\n", visto, m.start())
            visto = m.start()
            a = texto.rfind("\n", 0, m.start()) + 1
            b = texto.find("\n", m.end())
            b = len(texto) if b < 0 else b
            filas.append({"ruta": ruta, "archivo": nombre, "linea": linea, "columna": m.start() - a + 1,
                          "antes": texto[max(a, m.start() - 60):m.start()].lstrip(), "hallado": m.group(0).replace("\n", " ⏎ ")[:200],
                          "despues": texto[m.end():min(b, m.end() + 120)], "desde": pos[2 * k], "hasta": pos[2 * k + 1]})
            if len(filas) >= tope:
                return filas, True
    return filas, False


class BusquedaArchivos(QObject):
    cambiado = Signal()

    def __init__(self, archivos: Callable[[], list[tuple[str, str]]], parent=None):
        """`archivos`: qué se recorre, calculado en cada búsqueda: [(ruta, nombre visible)]."""
        super().__init__(parent)
        self._archivos = archivos
        self._modelo = ModeloLista(ROLES, parent=self)
        self._resumen = self._error = ""
        self._rutas: list[str] = []

    modelo = Property(QObject, lambda self: self._modelo, constant=True)
    resumen = Property(str, lambda self: self._resumen, notify=cambiado)
    error = Property(str, lambda self: self._error, notify=cambiado)
    rutas = Property("QVariantList", lambda self: self._rutas, notify=cambiado)
    total = Property(int, lambda self: self._modelo.filas, notify=cambiado)

    @Slot(str, bool, bool, bool, "QVariantMap")
    def buscar(self, patron: str, regex: bool, mayusculas: bool, palabra: bool, abiertos: dict) -> None:
        self._error = ""
        try:
            filas, recortado = buscar_en(self._archivos(), patron, regex, mayusculas, palabra, abiertos)
        except re.error as e:
            filas, recortado, self._error = [], False, f"Expresión regular no válida: {e}"
        self._modelo.poner(filas)
        self._rutas = list(dict.fromkeys(f["ruta"] for f in filas))
        n, a = len(filas), len(self._rutas)
        self._resumen = "" if not patron or self._error else "Sin coincidencias" if not n else \
            f"{n}{'+' if recortado else ''} coincidencia{'' if n == 1 else 's'} en {a} archivo{'' if a == 1 else 's'}"
        self.cambiado.emit()

    @Slot(int, result="QVariantMap")
    def fila(self, i: int) -> dict:
        return dict(self._modelo.fila(i)) if 0 <= i < self._modelo.filas else {}
