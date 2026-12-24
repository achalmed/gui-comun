"""gui_comun/iconos.py — un icono del tema con el color que se le pide, sin depender de cómo lo recoloree el tema (4.7).

`Kirigami.Icon` con `isMask` deja el color en manos del motor de iconos de KDE, que solo recolorea los SVG que llevan
la hoja de estilo de Breeze (`ColorScheme-Text`). Un icono simbólico de otro tema (Colloid, Papirus) con su color
escrito a mano sale tal cual: oscuro sobre un esquema oscuro si el tema de iconos es el claro. Aquí el icono se usa de
máscara: se pinta su silueta con el color pedido (`QPainter.CompositionMode_SourceIn`).

Solo se tiñe lo que es de un color. Un icono de varios colores (un triángulo naranja con su signo blanco) perdería el
dibujo al volverse silueta: ese se devuelve como viene.

    image://gui-comun-icono/<nombre>?<rrggbb | aarrggbb>          # lo pide `IconoTenido.qml`
    aplicacionStudio.iconos.simbolico("view-list-details")           # ¿sirve de máscara? (OpcionColor avisa si no)

Lo registra `Aplicacion`; sin ella (un componente suelto en un motor propio), `IconoTenido` cae a `Kirigami.Icon`.
"""

from __future__ import annotations

from urllib.parse import unquote

from gui_comun.qt import QColor, QIcon, QImage, QObject, QPainter, QQuickImageProvider, QSize, Slot

NOMBRE_PROVEEDOR = "gui-comun-icono"
LADO_ANALISIS = 32
# un píxel cuenta si es al menos medio opaco; un icono es de un color si casi todos sus píxeles se parecen al mediano
_OPACO = 128
_TOLERANCIA = 56
_PARECIDOS = 0.9
# por encima de esta parte del cuadro cubierta, la silueta es un bloque macizo (el icono de una aplicación)
_MACIZO = 0.7


def imagen(nombre: str, lado: int) -> QImage:
    """El icono `nombre` del tema a `lado` píxeles; una imagen nula si el tema no lo tiene."""
    icono = QIcon.fromTheme(nombre) if nombre else QIcon()
    if icono.isNull():
        return QImage()
    return icono.pixmap(QSize(lado, lado)).toImage().convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)


def _opacos(img: QImage) -> list[tuple[int, int, int]]:
    puntos = []
    for y in range(img.height()):
        for x in range(img.width()):
            c = img.pixelColor(x, y)
            if c.alpha() >= _OPACO:
                puntos.append((c.red(), c.green(), c.blue()))
    return puntos


def de_un_color(img: QImage) -> bool:
    """Si los píxeles opacos del icono son de un solo color (con el suavizado de sus bordes): se puede teñir."""
    puntos = _opacos(img)
    if not puntos:
        return True
    mediano = tuple(sorted(p[i] for p in puntos)[len(puntos) // 2] for i in range(3))
    cerca = sum(1 for p in puntos if max(abs(p[i] - mediano[i]) for i in range(3)) <= _TOLERANCIA)
    return cerca / len(puntos) >= _PARECIDOS


def cobertura(img: QImage) -> float:
    """La parte del cuadro que el icono cubre, de 0 a 1."""
    total = img.width() * img.height()
    return len(_opacos(img)) / total if total else 0.0


def es_simbolico(img: QImage) -> bool:
    """Si el icono sirve de máscara: de un color y sin llenar el cuadro (un trazo, no un bloque)."""
    return not img.isNull() and de_un_color(img) and cobertura(img) < _MACIZO


def tenir(img: QImage, color: QColor) -> QImage:
    """La silueta de `img` pintada de `color`."""
    salida = QImage(img)
    pintor = QPainter(salida)
    pintor.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    pintor.fillRect(salida.rect(), color)
    pintor.end()
    return salida


class ProveedorIconos(QQuickImageProvider):
    """`image://gui-comun-icono/<nombre>?<color>`: el icono teñido si es de un color; si no, como viene."""

    def __init__(self):
        super().__init__(QQuickImageProvider.ImageType.Image)

    def requestImage(self, ident, size=None, requested=None):   # noqa: N802  (la firma de Qt)
        nombre, _sep, tono = str(ident).partition("?")
        lado = 22
        if requested is not None and requested.isValid() and requested.width() > 0:
            lado = min(max(requested.width(), 8), 512)
        img = imagen(unquote(nombre), lado)
        if img.isNull():                       # el tema no lo tiene: un hueco, no un aviso en la consola
            img = QImage(lado, lado, QImage.Format.Format_ARGB32_Premultiplied)
            img.fill(0)
        else:
            color = QColor("#" + tono) if tono else QColor()
            if color.isValid() and de_un_color(img):
                img = tenir(img, color)
        if size is not None and hasattr(size, "setWidth"):
            size.setWidth(img.width())
            size.setHeight(img.height())
        return img


class Iconos(QObject):
    """Lo que QML pregunta de un icono del tema (`aplicacionStudio.iconos`)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._simbolicos: dict[str, bool] = {}
        self._avisados: set[str] = set()

    @Slot(str, result=bool)
    def existe(self, nombre: str) -> bool:
        return bool(nombre) and QIcon.hasThemeIcon(nombre)

    @Slot(str, result=bool)
    def simbolico(self, nombre: str) -> bool:
        """Si `nombre` sirve de máscara (un trazo de un color). Un icono que el tema no tiene no se juzga: True."""
        if nombre not in self._simbolicos:
            img = imagen(nombre, LADO_ANALISIS)
            self._simbolicos[nombre] = True if img.isNull() else es_simbolico(img)
        return self._simbolicos[nombre]

    @Slot(str, str)
    def avisar(self, componente: str, nombre: str) -> None:
        """Dice por stderr, una vez por icono, que `nombre` no es simbólico y `componente` no lo enmascara."""
        if nombre in self._avisados:
            return
        self._avisados.add(nombre)
        import sys
        print(f"{componente}: el icono «{nombre}» no es simbólico y no se enmascara; use uno «-symbolic» o iconoMonocromo: false",
              file=sys.stderr)
