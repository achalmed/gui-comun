"""gui_comun/acciones_edicion.py — las órdenes de edición de un studio con editor (4.5): las registra en sus `Acciones` y
devuelve el menú. Lo que hacen está en `gui_comun.edicion` (operaciones puras) y lo atiende `OrdenesEditor.qml`.

    menu = registrar_edicion(acciones, interfaz.pedir.emit)            # [nombre | "|" | ("Título", [...])]
    acciones.definir_menus([("&Editar", menu.elementos), …])
    menu.habilitar(acciones, hay_archivo)                              # en la disponibilidad del studio

Los atajos son los de Kate donde los tiene; `atajos={"editar.linea_borrar": "…"}` cambia los que choquen con los del studio.
`ordenes()` sirve igual para los menús propios de un lenguaje: filas (nombre, texto, icono, atajo, operación, argumento).
"""

from __future__ import annotations

from dataclasses import dataclass, field

LINEAS = [
    ("editar.linea_duplicar", "&Duplicar la línea o lo elegido", "edit-duplicate", "Ctrl+D", "linea.duplicar", ""),
    ("editar.linea_borrar", "&Borrar la línea", "edit-delete", "Ctrl+Shift+Backspace", "linea.borrar", ""),
    ("editar.linea_borrar_fin", "Borrar hasta el &final de la línea", "", None, "linea.borrar_fin", ""),
    ("editar.linea_subir", "&Subir la línea", "go-up", "Alt+Up", "linea.subir", ""),
    ("editar.linea_bajar", "Ba&jar la línea", "go-down", "Alt+Down", "linea.bajar", ""),
    ("editar.linea_unir", "&Unir las líneas", "", "Ctrl+J", "linea.unir", ""),
    "|",
    ("editar.lineas_ordenar", "&Ordenar de la A a la Z", "view-sort-ascending", None, "lineas.ordenar", ""),
    ("editar.lineas_ordenar_desc", "Ordenar de la &Z a la A", "view-sort-descending", None, "lineas.ordenar", "desc"),
    ("editar.lineas_unicas", "&Quitar las líneas repetidas", "", None, "lineas.unicas", ""),
    ("editar.lineas_espacios", "Quitar los &espacios sobrantes", "", None, "lineas.espacios", ""),
    "|",
    ("editar.sangrar", "Aumentar la sangría", "format-indent-more", None, "sangrar", ""),
    ("editar.desangrar", "Disminuir la sangría", "format-indent-less", None, "desangrar", ""),
]
SELECCION = [
    ("editar.elegir_palabra", "La &palabra", "", None, "palabra.elegir", ""),
    ("editar.elegir_linea", "La &línea", "", None, "linea.elegir", ""),
    ("editar.elegir_parrafo", "El pá&rrafo", "", None, "parrafo.elegir", ""),
    ("editar.elegir_par", "Dentro del &delimitador", "code-block", "Ctrl+Shift+M", "par.elegir", ""),
    ("editar.elegir_siguiente", "La &siguiente aparición", "edit-find", "Ctrl+F3", "siguiente.elegir", ""),
]
MAYUSCULAS = [
    ("editar.mayusculas", "&MAYÚSCULAS", "format-text-uppercase", "Ctrl+U", "mayusculas", ""),
    ("editar.minusculas", "mi&núsculas", "format-text-lowercase", "Ctrl+Shift+U", "minusculas", ""),
    ("editar.titulo", "Mayúscula en Cada &Palabra", "format-text-capitalize", None, "titulo", ""),
]
DELIMITADORES = [
    ("editar.par_ir", "&Ir a la pareja", "", "Ctrl+M", "par.ir", ""),
    ("editar.par_quitar", "&Quitar los delimitadores", "", None, "par.quitar", ""),
    ("editar.par_desajuste", "Primer delimitador &sin pareja", "", None, "par.desajuste", ""),
]


def ordenes(acciones, emitir, filas: list, grupo: str) -> list:
    """Registra cada fila (nombre, texto, icono, atajo, operación, argumento[, descripción]) como una acción que pide
    `operar`; devuelve sus nombres, con los «|» y los submenús `(título, filas)` en su sitio."""
    salida = []
    for fila in filas:
        if fila == "|":
            salida.append("|")
        elif len(fila) == 2:
            salida.append((fila[0], ordenes(acciones, emitir, fila[1], grupo)))
        else:
            nombre, texto, icono, atajo, op, arg = fila[:6]
            acciones.registrar(nombre, texto, icono, atajo, grupo, habilitada=False, descripcion=fila[6] if len(fila) > 6 else "",
                               al_disparar=lambda *_, op=op, arg=arg: emitir("operar", {"op": op, "arg": arg}))
            salida.append(nombre)
    return salida


def nombres_de(elementos: list) -> list[str]:
    """Los nombres de las acciones de un menú, submenús incluidos."""
    salida = []
    for e in elementos:
        if isinstance(e, tuple):
            salida += nombres_de(e[1])
        elif e != "|":
            salida.append(e)
    return salida


@dataclass
class MenuEdicion:
    elementos: list
    nombres: list[str] = field(default_factory=list)
    _estado: bool | None = None

    def habilitar(self, acciones, hay_archivo: bool) -> None:
        """Todas a la vez, y solo si cambió: son muchas y la disponibilidad se recalcula a menudo."""
        if hay_archivo != self._estado:
            self._estado = hay_archivo
            for n in self.nombres:
                acciones.habilitar(n, hay_archivo)


def registrar_edicion(acciones, emitir, atajos: dict | None = None, proyecto: str = "el proyecto") -> MenuEdicion:
    """Las órdenes comunes: líneas, selección, mayúsculas, delimitadores, recorrido, marcadores, zoom, fragmentos, análisis
    y la búsqueda en `proyecto` (cómo se llama aquí el conjunto de archivos)."""
    def pedir(que, **datos):
        return lambda *_: emitir(que, datos)

    def registrar(nombre, texto, icono, atajo, que, descripcion="", **datos):
        acciones.registrar(nombre, texto, icono, atajo, "Editar", habilitada=False, al_disparar=pedir(que, **datos), descripcion=descripcion)
        return nombre

    lineas = ordenes(acciones, emitir, LINEAS, "Editar")
    lineas.append(registrar("editar.lineas_cortar", "&Cortar los párrafos a un ancho…", "format-justify-left", None, "preguntar",
                            "Saltos de línea de verdad, conservando la sangría", titulo="Cortar las líneas", etiqueta="Columnas",
                            valor="100", op="lineas.cortar", aceptar="Cortar", sugerencias=["72", "80", "100", "120"]))
    seleccion = ordenes(acciones, emitir, SELECCION, "Editar")
    mayusculas = ordenes(acciones, emitir, MAYUSCULAS, "Editar")
    delimitadores = ordenes(acciones, emitir, DELIMITADORES, "Editar")
    recorrido = [
        registrar("editar.atras", "&Atrás", "go-previous", "Alt+Left", "recorrer", "El lugar donde estabas antes del último salto", paso=-1),
        registrar("editar.adelante", "A&delante", "go-next", "Alt+Right", "recorrer", paso=1),
        registrar("editar.cambio_anterior", "&Cambio anterior", "", "Ctrl+H", "cambio", "La línea que cambiaste antes", paso=-1),
        registrar("editar.cambio_siguiente", "Ca&mbio siguiente", "", "Ctrl+Shift+H", "cambio", paso=1), "|",
        registrar("editar.marcador", "Poner o quitar un &marcador", "bookmark-new", "Ctrl+F2", "marcador", "También con un clic en el número de línea"),
        registrar("editar.marcador_siguiente", "Marcador &siguiente", "go-down-search", "F2", "marcador_vecino", paso=1),
        registrar("editar.marcador_anterior", "Marcador a&nterior", "go-up-search", "Shift+F2", "marcador_vecino", paso=-1),
        registrar("editar.marcadores_quitar", "&Quitar todos los marcadores", "bookmark-remove", None, "marcadores_quitar"),
    ]
    zoom = [
        registrar("editar.letra_mayor", "&Letra más grande", "zoom-in", "Ctrl++", "zoom", "También Ctrl+rueda en el editor", paso=1),
        registrar("editar.letra_menor", "Letra más &pequeña", "zoom-out", "Ctrl+-", "zoom", paso=-1),
        registrar("editar.letra_normal", "Letra &normal", "zoom-original", "Ctrl+0", "zoom", paso=0),
    ]
    buscar = registrar("editar.buscar_proyecto", f"Buscar en todo {proyecto}…", "edit-find-project", "Ctrl+Shift+G", "buscar_proyecto",
                       "Todos sus archivos a la vez, con lo que aún no guardaste; también reemplaza")
    fragmentos = registrar("editar.fragmentos", "&Fragmentos…", "insert-text", None, "fragmentos",
                           "Tus trozos de texto con su disparador: escríbelo y Tab lo expande")
    fragmento = registrar("editar.fragmento_nuevo", "&Guardar lo elegido como fragmento…", "list-add", None, "fragmento_nuevo")
    analizar = registrar("editar.analizar", "&Analizar el texto…", "office-chart-bar", None, "analizar",
                         "Palabras, oraciones, lo que más se repite y las repeticiones cercanas del archivo o de lo elegido")
    elementos = [("&Líneas", lineas), ("&Seleccionar", seleccion), ("&Mayúsculas y minúsculas", mayusculas), ("&Delimitadores", delimitadores),
                 ("&Ir a", recorrido), ("Tamaño de &letra", zoom), "|", buscar, fragmentos, fragmento, analizar]
    for nombre, atajo in (atajos or {}).items():
        acciones.fijar_atajo(nombre, atajo)
    return MenuEdicion(elementos, nombres_de(elementos))
