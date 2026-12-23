"""gui_comun/comprobacion.py — el controlador de una comprobación de sintaxis mientras se escribe (4.5).

El studio da la función que sabe del lenguaje: `comprobar(ruta, texto) -> [{nivel, titulo, linea, columna?, causa?,
accion?, detalle?}]` (nivel: error · aviso · informacion). Aquí solo se guarda el resultado del archivo actual, con los
roles que pinta `ListaErrores`, y sus cuentas. Solo lee; nunca cambia el texto.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from gui_comun.modelos import ModeloLista
from gui_comun.qt import QObject, Property, Signal, Slot

ROLES = ("nivel", "titulo", "mensaje", "causa", "accion", "detalle", "ubicacion", "linea", "columna")
_ORDEN = {"error": 0, "aviso": 1, "informacion": 2}


class Comprobacion(QObject):
    cambiado = Signal()

    def __init__(self, comprobar: Callable[[str, str], list[dict]], consola=None, parent=None):
        super().__init__(parent)
        self._comprobar, self.consola = comprobar, consola
        self._modelo = ModeloLista(ROLES, parent=self)
        self._ruta = ""
        self._lineas: dict[str, str] = {}

    modelo = Property(QObject, lambda self: self._modelo, constant=True)
    ruta = Property(str, lambda self: self._ruta, notify=cambiado)
    total = Property(int, lambda self: self._modelo.filas, notify=cambiado)
    errores = Property(int, lambda self: sum(f["nivel"] == "error" for f in self._modelo.todas()), notify=cambiado)
    lineas = Property("QVariantMap", lambda self: self._lineas, notify=cambiado)     # {"12": "error"}: el margen del editor

    @Slot(str, str)
    def revisar(self, ruta: str, texto: str) -> None:
        try:
            hallazgos = self._comprobar(ruta, texto) if ruta else []
        except Exception as e:          # noqa: BLE001  (un fallo del comprobador no interrumpe la escritura: se anota)
            hallazgos = []
            if self.consola is not None:
                self.consola.registrar("warn", f"Comprobación de {Path(ruta).name}: {type(e).__name__}: {e}")
        filas = [{**dict.fromkeys(ROLES, ""), "columna": 0, "ubicacion": Path(ruta).name, **h} for h in hallazgos]
        filas.sort(key=lambda f: (f["linea"], _ORDEN.get(f["nivel"], 3)))
        lineas: dict[str, str] = {}
        for f in filas:
            clave = str(f["linea"])
            if clave not in lineas or _ORDEN.get(f["nivel"], 3) < _ORDEN.get(lineas[clave], 3):
                lineas[clave] = f["nivel"]
        if ruta == self._ruta and filas == self._modelo.todas():
            return
        self._ruta, self._lineas = ruta, lineas
        self._modelo.poner(filas)
        self.cambiado.emit()

    @Slot(int, result=int)
    def lineaDe(self, i: int) -> int:
        return int(self._modelo.fila(i)["linea"]) if 0 <= i < self._modelo.filas else 0

    @Slot(int, int, result=int)
    def vecina(self, linea: int, paso: int) -> int:
        """La línea del hallazgo siguiente (paso 1) o anterior (−1) a `linea`, dando la vuelta; 0 si no hay ninguno."""
        n = sorted({f["linea"] for f in self._modelo.todas()})
        if not n:
            return 0
        return next((x for x in n if x > linea), n[0]) if paso > 0 else next((x for x in reversed(n) if x < linea), n[-1])
