"""gui_comun/nucleo.py — `Aplicacion`: lo que un studio QML necesita para arrancar, en una sola llamada.

    from gui_comun.nucleo import Aplicacion
    app = Aplicacion("git-studio", "Git Studio", version="2.0.0")
    app.exponer("repos", modelo_repos)            # propiedades de contexto para QML
    sys.exit(app.ejecutar(RUTA / "qml" / "Main.qml", humo="--smoke" in sys.argv))

Hace, en este orden: fija el estilo de QtQuick Controls (`org.kde.desktop`, el de Plasma, que trae Breeze y el
esquema de color del usuario) y el idioma de la interfaz; crea la `QApplication` con organización, nombre,
versión y nombre de escritorio (la ventana se agrupa con su lanzador en Wayland); carga las traducciones al español
de Qt y de Kirigami (las de Kirigami Addons las lee KI18n del entorno `LANGUAGE`); crea el motor QML y le añade la
ruta del módulo `GuiComun` (`gui_comun/qml`); crea el registro de errores (`errores`) y la integración con el
escritorio (`escritorio`) y los expone. Si un módulo QML falta (Kirigami no instalado), lo dice con claridad.

4.3: si el escritorio pide ventanas translúcidas (Kvantum con `translucent_windows` y `blurring`, como Dolphin), pide
el búfer con canal alfa antes de crear la aplicación y, con la ventana cargada, el desenfoque a KWin; QML lo lee en
`aplicacionStudio.translucidez` (véase `gui_comun.translucidez`).

4.4: aplica el esquema de color elegido para la familia (`gui_comun.esquemas`: el del sistema, «como Dolphin» con los
colores de Kvantum, o uno instalado) antes de cargar el QML.

**Por qué `QApplication` y no `QGuiApplication` (3.0).** El tema de plataforma de KDE (`KDEPlasmaPlatformTheme6`)
solo ofrece su diálogo de archivos nativo (el de Dolphin: lugares, vista previa, filtros, la barra de rutas) cuando
la aplicación es una `QApplication`: es un widget (`KFileWidget`). Con una `QGuiApplication`, `FileDialog` y
`FolderDialog` de `QtQuick.Dialogs` caen a su implementación en QML, que no se parece a nada del escritorio (el
«selector de archivos extraño» que vio el autor; comprobado en Plasma 6.6 Wayland el 2026-11-02, ver
`docs/integracion-kde.md`). El estilo `org.kde.desktop` también pinta sus controles con el `QStyle` del sistema solo si
hay `QApplication`. Así lo hacen las aplicaciones de Kirigami de KDE. La interfaz sigue siendo QML: de `QtWidgets`
solo se usa la clase de la aplicación.

No construye interfaz ni conoce ningún studio: la presentación es del QML de cada uno.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from gui_comun import __version__ as _VERSION_GUI_COMUN
from gui_comun import errores as _errores
from gui_comun import esquemas as _esquemas
from gui_comun import i18n
from gui_comun import iconos as _iconos
from gui_comun import tareas as _tareas
from gui_comun import translucidez as _translucidez
from gui_comun.escritorio import Escritorio
from gui_comun.notificaciones import Notificador
from gui_comun.qt import (BINDING, Property, QApplication, QCoreApplication, QCursor, QEvent, QGuiApplication, QIcon, QObject, QPoint,
                          QQmlApplicationEngine, QQmlPropertyMap, QQuickWindow, Qt, QTimer, QTranslator, QUrl, cast,
                          Slot, version_qt)

RUTA_QML = Path(__file__).resolve().parent / "qml"          # el módulo QML GuiComun vive en gui_comun/qml/GuiComun/
ESTILO = "org.kde.desktop"
ORGANIZACION = "EdisonAchalma"

# dónde están las traducciones instaladas (Kubuntu/Debian/Fedora); se prueban todas y se cargan las que existan
_RUTAS_QT = ("/usr/share/qt6/translations", "/usr/lib/qt6/translations", "/usr/lib64/qt6/translations")
_RUTAS_KDE = ("/usr/share/locale/{idioma}/LC_MESSAGES",)
_MODULOS_MINIMOS = ("org.kde.kirigami", "org.kde.kirigamiaddons.formcard")


def preparar_entorno(idioma: str = "es") -> None:
    """Variables que deben estar antes de crear la aplicación: estilo de Controls y lengua de la interfaz.

    `QT_QUICK_CONTROLS_STYLE` solo si el usuario no fijó otro. `LANGUAGE` se antepone (no se pisa): es lo que leen
    KI18n (Kirigami Addons) y QLocale::uiLanguages; las cadenas propias de los studios ya están en español."""
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", ESTILO)
    if idioma:
        previo = os.environ.get("LANGUAGE", "")
        if not previo.split(":")[0].startswith(idioma):
            os.environ["LANGUAGE"] = ":".join(p for p in (idioma, previo) if p)


def cargar_traducciones(app, idioma: str = "es") -> list[str]:
    """Instala las traducciones de Qt (diálogos, atajos, menús contextuales) y de Kirigami. Devuelve las cargadas."""
    cargadas: list[str] = []
    pedidas = [(f"qtbase_{idioma}", _RUTAS_QT), (f"qtdeclarative_{idioma}", _RUTAS_QT),
               ("libkirigami6_qt", tuple(r.format(idioma=idioma) for r in _RUTAS_KDE))]
    for nombre, rutas in pedidas:
        for ruta in rutas:
            traductor = QTranslator(app)
            if Path(ruta).is_dir() and traductor.load(nombre, ruta):
                app.installTranslator(traductor)
                cargadas.append(nombre)
                break
    return cargadas


class Aplicacion:
    """La aplicación de un studio QML: `QApplication` + motor QML con el módulo `GuiComun`, `errores` y `escritorio`."""

    def __init__(self, app_id: str, nombre: str, *, version: str = "", organizacion: str = ORGANIZACION,
                 idioma: str = "es", argv: list[str] | None = None, nombre_ajustes: str | None = None):
        """`app_id` es el nombre del `.desktop` (`git-studio`); `nombre_ajustes`, el `applicationName` de QSettings
        (por omisión el que ya usaba el studio en 1.x, para conservar sus preferencias: p. ej. `GitStudio`)."""
        preparar_entorno(idioma)
        self.app_id, self.nombre, self.version, self.idioma = app_id, nombre, version, idioma
        QGuiApplication.setOrganizationName(organizacion)
        # el Settings de QtCore (QML) se niega a abrir sin dominio («organizationDomain» sin fijar): en Linux no cambia
        # la ruta de los ajustes, que sale del nombre de la organización y de la aplicación
        if not QGuiApplication.organizationDomain():
            QGuiApplication.setOrganizationDomain(f"{organizacion.lower()}.local")
        QGuiApplication.setApplicationName(nombre_ajustes or app_id)
        QGuiApplication.setApplicationDisplayName(nombre)
        if version:
            QGuiApplication.setApplicationVersion(version)
        QGuiApplication.setDesktopFileName(app_id)
        # 4.3: ¿ventana translúcida? (Python puro: Kvantum, el ajuste y el entorno); el canal alfa, antes de la ventana
        nombres = (app_id, nombre_ajustes or app_id, nombre, Path((argv if argv is not None else sys.argv or [""])[0]).name)
        preferida = _translucidez.leer_preferencia(organizacion)
        self.decision_translucidez = _translucidez.decidir(nombres, preferida=preferida)
        # QApplication (no QGuiApplication): el diálogo de archivos de KDE y el QStyle de org.kde.desktop la necesitan
        # (ver el docstring del módulo); sin QtWidgets en el binding, la de siempre
        clase = QApplication if QApplication is not None else QGuiApplication
        if self.decision_translucidez.posible:
            _translucidez.preparar_superficie(app_creada=clase.instance() is not None)
        if clase.instance() is None:
            # 3.1: QtWebEngine de QML (la vista previa de Quarto) exige el contexto OpenGL compartido antes de crear la
            # aplicación; no cuesta nada a quien no lo usa (pedido por Quarto Studio, registro de la reingeniería)
            QCoreApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts, True)
        self.app = clase.instance() or clase(argv if argv is not None else sys.argv)
        if not QIcon.themeName():               # sin tema de escritorio (offscreen, otro entorno): el de Plasma
            QIcon.setThemeName("breeze")
        self.traducciones = cargar_traducciones(self.app, idioma)
        # 4.4: el esquema de color elegido para la familia (predeterminado, como Dolphin o uno instalado), antes del QML
        self.esquemas = _esquemas.Esquemas(self.app, nombres, organizacion)
        _esquemas.fijar_predeterminado(self.esquemas)
        self.motor = QQmlApplicationEngine()
        self.motor.addImportPath(str(RUTA_QML))
        self.motor.quit.connect(self.app.quit)
        self.iconos = _iconos.Iconos()                           # 4.7: iconos teñidos sin depender del tema
        self._proveedor_iconos = _iconos.ProveedorIconos()
        self.motor.addImageProvider(_iconos.NOMBRE_PROVEEDOR, self._proveedor_iconos)
        self.traduccion = i18n.instalar(self.motor, idioma)      # i18n* de KI18n para el QML de Kirigami Addons
        self.studio = QQmlPropertyMap()                           # todo lo expuesto, también como `studio.<nombre>`
        self.motor.rootContext().setContextProperty("studio", self.studio)
        self._avisos: list[str] = []
        self.motor.warnings.connect(self._anotar_avisos)
        self._raiz = None
        self.espera_al_salir_ms = 5000                            # 4.7: lo que `ejecutar` espera a los hilos de las tareas
        self.errores = _errores.Errores()                         # 3.0: errores presentables
        _errores.fijar_predeterminado(self.errores)               # Tareas y Escritorio lo usan sin que nadie se lo pase
        self.escritorio = Escritorio(self.errores)                # 3.0: abrir, mostrar en Dolphin, abrir carpeta
        self.exponer("errores", self.errores)
        self.exponer("escritorio", self.escritorio)
        self.notificador = Notificador(app_id, nombre)           # 4.1: los avisos van a las notificaciones de KDE
        self.exponer("notificador", self.notificador)
        # 4.3: aquí (ya con plataforma) se pregunta a KWin si ofrece el desenfoque, solo si la decisión lo permite
        self.translucidez = _translucidez.Translucidez(self.decision_translucidez, organizacion, preferida=preferida)
        self.datos = DatosStudio(self)
        self.exponer("aplicacionStudio", self.datos)

    # ------------------------------------------------------------------ QML
    def exponer(self, nombre: str, objeto) -> None:
        """Un objeto que todo el QML ve como `nombre` y como `studio.<nombre>` (controladores, modelos, acciones).

        La segunda forma evita la sombra de una propiedad homónima del componente (`acciones: studio.acciones`)."""
        self.motor.rootContext().setContextProperty(nombre, objeto)
        self.studio.insert(nombre, objeto)

    def error(self, descripcion: str, causa: str = "", recurso: str = "", accion: str = "", detalle: str = "",
              nivel: str = "error") -> dict:
        """Presenta un error al usuario (la ventana lo muestra en un `DialogoError`): qué pasó, la causa probable, el
        archivo o recurso, la acción recomendada y el detalle técnico desplegable. Atajo de `self.errores.presentar`."""
        return self.errores.presentar(descripcion, causa, recurso, accion, detalle, nivel)

    def cargar(self, ruta_qml: str | Path) -> bool:
        """Carga el `Main.qml` del studio; False (con el motivo en stderr) si no se pudo."""
        ruta = Path(ruta_qml)
        if not ruta.is_file():
            print(f"{self.nombre}: no existe {ruta}", file=sys.stderr)
            return False
        self.motor.load(QUrl.fromLocalFile(str(ruta)))
        raices = self.motor.rootObjects()
        if not raices:
            print(self.mensaje_de_fallo(), file=sys.stderr)
            return False
        self._raiz = raices[0]
        self.translucidez.aplicar(self.ventana())      # 4.3: el desenfoque de KWin; si falla, la ventana queda opaca
        return True

    def ejecutar(self, ruta_qml: str | Path, humo: bool = False) -> int:
        """Carga y entra al bucle de eventos; con `humo`, cierra en cuanto arranca (prueba de humo)."""
        if not self.cargar(ruta_qml):
            return 1
        if humo:
            QTimer.singleShot(0, self.app.quit)
        codigo = self.app.exec()
        self.cerrar()
        # 4.7: la ventana, al destruirse, aún puede lanzar tareas; con un hilo vivo al salir Qt aborta (código 250)
        _tareas.esperar_todas(self.espera_al_salir_ms, cancelar=True)
        return codigo

    def cerrar(self) -> None:
        """Destruye el motor (y con él la ventana) antes de que Python libere los objetos expuestos: así ninguna
        ligadura de QML ve un objeto nulo al salir ni la salida termina en violación de segmento."""
        if self.motor is None:
            return
        self._raiz = None
        for raiz in self.motor.rootObjects():      # primero la ventana (sus ligaduras aún ven el contexto entero)
            raiz.deleteLater()
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.motor.deleteLater()                   # después el motor
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.motor = None
        if _errores.predeterminado() is self.errores:
            _errores.fijar_predeterminado(None)
        if _esquemas.predeterminado() is self.esquemas:
            _esquemas.fijar_predeterminado(None)

    def ventana(self):
        """La ventana raíz como `QQuickWindow` (para capturas, geometría, foco)."""
        return cast(self._raiz, QQuickWindow) if self._raiz is not None else None

    def sin_pantalla(self) -> bool:
        """Si la aplicación corre sin pantalla (`offscreen`, `minimal`): una captura o una prueba."""
        return QGuiApplication.platformName() in ("offscreen", "minimal")

    def apartar_puntero(self) -> None:
        """4.7: sin pantalla el puntero nace en la esquina de la ventana, sobre el primer menú, que saldría resaltado
        en todas las capturas: lo lleva al borde inferior. Con pantalla no hace nada (el puntero es del usuario)."""
        ventana = self.ventana()
        if ventana is not None and self.sin_pantalla():
            QCursor.setPos(ventana.mapToGlobal(QPoint(ventana.width() // 2, max(0, ventana.height() - 4))))

    def repintar(self) -> None:
        """4.7: obliga a repintar la escena entera, en su orden (un píxel de ancho, ida y vuelta). Sin pantalla pinta
        el renderizador de software, que repinta solo lo que cambió: un icono de máscara que se tiñe de nuevo con un
        diálogo modal abierto quedaba pintado sobre el fondo del diálogo."""
        ventana = self.ventana()
        if ventana is None:
            return
        ancho = ventana.width()
        ventana.setWidth(ancho + 1)
        self.app.processEvents()
        ventana.setWidth(ancho)
        self.app.processEvents()

    def capturar(self, ruta_png: str | Path, espera_ms: int = 1500, salir: bool = True, *, cuando=None,
                 plazo_ms: int = 15000, repintar: bool = True, asentar_ms: int = 300,
                 al_capturar=None) -> None:
        """Guarda una captura de la ventana cuando lleve `espera_ms` dibujándose (documentación y galería).

        4.7: `cuando` es una condición (`lambda: not biblioteca.cargando`) que se espera, además de `espera_ms`, hasta
        `plazo_ms`: con la máquina ocupada un tiempo fijo no basta y la foto salía a medio cargar. Si el plazo se
        acaba, captura igual y lo dice por stderr. Antes de la foto aparta el puntero (sin pantalla) y repinta la
        escena (`repintar=False` lo omite) y le da `asentar_ms` para asentarse. `al_capturar(ruta, a_tiempo)` avisa cuando la foto está guardada."""
        import time
        QTimer.singleShot(0, self.apartar_puntero)          # con la ventana ya cargada (o al empezar el bucle de eventos)
        limite = time.monotonic() + (espera_ms + plazo_ms) / 1000

        def _lista() -> bool:
            try:
                return cuando is None or bool(cuando())
            except Exception as exc:      # noqa: BLE001 — una condición que revienta no deja la captura sin hacer
                print(f"{self.nombre}: la condición de la captura falló: {exc}", file=sys.stderr)
                return True

        def _capturar():
            a_tiempo = _lista()
            if not a_tiempo and time.monotonic() < limite:
                QTimer.singleShot(100, _capturar)
                return
            if not a_tiempo:
                print(f"{self.nombre}: la captura no esperó más ({plazo_ms} ms): {ruta_png}", file=sys.stderr)
            ventana = self.ventana()
            if ventana is not None:
                self.apartar_puntero()
                if repintar:
                    self.repintar()
            # el repintado recoloca la escena: sus animaciones breves (una barra que se llena) acaban antes de la foto
            QTimer.singleShot(asentar_ms if ventana is not None and repintar else 0, lambda: _foto(a_tiempo))

        def _foto(a_tiempo: bool):
            ventana = self.ventana()
            if ventana is not None:
                ventana.grabWindow().save(str(ruta_png))
            if al_capturar is not None:
                al_capturar(str(ruta_png), a_tiempo)
            if salir:
                self.app.quit()
        QTimer.singleShot(espera_ms, _capturar)

    # ------------------------------------------------------------- errores
    def _anotar_avisos(self, avisos) -> None:
        for aviso in avisos:
            self._avisos.append(aviso.toString())

    def mensaje_de_fallo(self) -> str:
        faltan = [m for m in _MODULOS_MINIMOS if any(m in a and "is not installed" in a for a in self._avisos)]
        lineas = [f"{self.nombre}: no se pudo cargar la interfaz QML ({BINDING}, Qt {version_qt()})."]
        lineas += self._avisos[-8:]
        if faltan:
            lineas.append("Falta un módulo QML de KDE. En Kubuntu/Debian: sudo apt install qml6-module-org-kde-kirigami "
                          "qml6-module-org-kde-kirigamiaddons-formcard qml6-module-org-kde-desktop")
        lineas.append("Los studios corren con el Python del sistema (/usr/bin/python3), cuyo Qt es el que trae Kirigami.")
        return "\n".join(lineas)


class DatosStudio(QObject):
    """Lo que `aplicacionStudio` ofrece a QML: identidad y versiones (para «Acerca de» y el título de la ventana)."""

    def __init__(self, aplicacion: Aplicacion):
        super().__init__()
        self._a = aplicacion

    @Property(str, constant=True)
    def appId(self) -> str:
        return self._a.app_id

    @Property(str, constant=True)
    def nombre(self) -> str:
        return self._a.nombre

    @Property(str, constant=True)
    def version(self) -> str:
        return self._a.version

    @Property(str, constant=True)
    def binding(self) -> str:
        return BINDING

    @Property(str, constant=True)
    def versionGuiComun(self) -> str:
        return _VERSION_GUI_COMUN

    @Property(str, constant=True)
    def versionQt(self) -> str:
        return version_qt()

    @Property(QObject, constant=True)
    def errores(self):
        """3.0: el registro de errores (`gui_comun.errores.Errores`); `VentanaBase` lo muestra."""
        return self._a.errores

    @Property(QObject, constant=True)
    def escritorio(self):
        """3.0: la integración con el escritorio (`gui_comun.escritorio.Escritorio`)."""
        return self._a.escritorio

    @Property(QObject, constant=True)
    def translucidez(self):
        """4.3: la ventana translúcida y desenfocada (`gui_comun.translucidez.Translucidez`): `activa`, `opacidad`,
        `posible`, `motivo`, `preferida` y `preferir(bool)`; `VentanaBase` y `FondoVentana` la leen."""
        return self._a.translucidez

    @Property(QObject, constant=True)
    def esquemas(self):
        """4.4: el esquema de color de la familia (`gui_comun.esquemas.Esquemas`): `actual`, `opciones`,
        `seleccionLlena`, `alfaSeleccion`, `elegir(id)`."""
        return self._a.esquemas

    @Property(QObject, constant=True)
    def iconos(self):
        """4.7: los iconos del tema como máscara (`gui_comun.iconos.Iconos`): `simbolico(nombre)`, `existe(nombre)`;
        `IconoTenido` pide los suyos a `image://gui-comun-icono/`."""
        return self._a.iconos

    @Slot(str, "QVariantMap", result=str)
    def markdownHtml(self, texto: str, tema: dict) -> str:
        """4.2: un documento Markdown como HTML con los colores del tema que pasa QML (`VistaTexto` en Markdown):
        {texto, tenue, borde, fondoCabecera, fondoCodigo, enlace}. Véase `gui_comun.markdown_html`."""
        from gui_comun.markdown_html import html_de_markdown
        colores = {}
        for clave, valor in (tema or {}).items():
            nombre = getattr(valor, "name", None)          # un color de QML llega como QColor
            colores[clave] = nombre() if callable(nombre) else str(valor)
        return html_de_markdown(texto, colores)
