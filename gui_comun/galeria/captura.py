"""gui_comun/galeria/captura.py — el entorno de una captura: aislado del autor, pero con el aspecto de su escritorio.

Cada `capturar.py` de la familia resolvía esto a su manera y dos lo hacían mal (4.6, lo hallaron los diagnósticos de
Pichay y de Waqaychay): mandar `XDG_DATA_HOME` a una carpeta temporal esconde el tema de iconos y los esquemas de color
instalados en la carpeta de datos del usuario (todo sale con el icono «desconocido»), y `KDE_COLOR_SCHEME_PATH` no cambia
el esquema sin pantalla (la captura «oscura» sale clara).

    from gui_comun.galeria.captura import entorno_de_captura
    env = entorno_de_captura(carpeta, esquema="LliphiOscuro.colors")
    subprocess.run([sys.executable, "main.py", ...], env=env)      # o, antes de importar Qt: os.environ.update(env)

Qué deja:
- preferencias, caché y datos de la aplicación en `carpeta` (`XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`): una
  captura no le cambia nada al autor ni enseña lo suyo;
- los iconos, esquemas y tipografías del usuario a la vista por `XDG_DATA_DIRS` (solo lectura);
- el esquema pedido, con Kvantum a juego (`esquema.entorno_con_esquema`), o el del escritorio si no se pide ninguno;
- sin pantalla (`offscreen`) y con el tema de plataforma de KDE, salvo que el entorno ya diga otra cosa.

4.7: las cachés que cuesta rehacer se quedan en las del usuario. Con `XDG_CACHE_HOME` temporal matplotlib rehacía su
índice de tipografías en cada captura, y con la carpeta de inicio cambiada (`casa=`, o un `HOME` que ya llega distinto
del de la cuenta) luaotfload rehacía su base de fuentes (40 s por captura con LuaLaTeX): `MPLCONFIGDIR` y `TEXMFVAR`
apuntan a las reales, salvo que el entorno ya las fije. Son cachés: no enseñan nada del autor en la captura.
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .esquema import entorno_con_esquema

# lo que da el aspecto del escritorio, copiado a la configuración temporal cuando no se pide un esquema
_ASPECTO = ("kdeglobals", "kcminputrc", "kwinrc", "Kvantum", "fontconfig")


def casa_del_usuario() -> Path:
    """La carpeta de inicio de la cuenta, aunque `HOME` ya esté cambiada (un capturador con la casa temporal)."""
    try:
        import pwd
        return Path(pwd.getpwuid(os.getuid()).pw_dir)
    except (ImportError, KeyError):
        return Path.home()


def datos_del_usuario() -> Path:
    """La carpeta de datos real del usuario (donde están sus iconos y esquemas), aunque `XDG_DATA_HOME` o `HOME` ya
    estén cambiadas."""
    return casa_del_usuario() / ".local" / "share"


def texmfvar_del_usuario() -> Path | None:
    """El `TEXMFVAR` de la cuenta (`~/.texliveAAAA/texmf-var`, el más reciente), donde luaotfload guarda su base de
    fuentes; None si no hay TeX Live de usuario."""
    candidatos = sorted(p for p in casa_del_usuario().glob(".texlive*/texmf-var") if p.is_dir())
    return candidatos[-1] if candidatos else None


def cache_del_usuario() -> Path:
    """La caché real de la cuenta (`~/.cache`), aunque `XDG_CACHE_HOME` o `HOME` estén cambiadas."""
    return casa_del_usuario() / ".cache"


def entorno_de_captura(carpeta: str | Path, esquema: str | Path | None = None, *, sin_pantalla: bool = True,
                       graficos: bool = False, base: dict[str, str] | None = None,
                       casa: str | Path | None = None) -> dict[str, str]:
    """El entorno de un proceso que captura una ventana de la familia.

    `carpeta`: temporal, de quien llama (se crean dentro `config`, `cache` y `data`). `esquema`: un `.colors`; sin él, el
    del escritorio. `graficos`: pide el renderizador `rhi` de Qt Quick, con el que los gráficos de QuickCharts se dibujan
    sin pantalla (más lento; solo para las vistas con gráficos). `base`: el entorno de partida (por omisión, el actual).
    `casa` (4.7): una carpeta de inicio temporal (`HOME`), para que ninguna ruta de la captura enseñe la del autor."""
    carpeta = Path(carpeta)
    config, cache, datos = carpeta / "config", carpeta / "cache", carpeta / "data"
    for d in (config, cache, datos):
        d.mkdir(parents=True, exist_ok=True)
    partida = dict(os.environ if base is None else base)
    config_usuario = Path(partida.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    if esquema:
        previo = os.environ.get("XDG_CONFIG_HOME")
        try:      # `entorno_con_esquema` lee el kdeglobals de XDG_CONFIG_HOME: el de partida, no el de una captura anterior
            os.environ["XDG_CONFIG_HOME"] = str(config_usuario)
            env = entorno_con_esquema(Path(esquema).expanduser().resolve(), config)
        finally:
            if previo is None:
                os.environ.pop("XDG_CONFIG_HOME", None)
            else:
                os.environ["XDG_CONFIG_HOME"] = previo
        env = {**partida, **{k: env[k] for k in ("XDG_CONFIG_HOME", "QT_QPA_PLATFORMTHEME")}}
    else:
        for nombre in _ASPECTO:
            origen = config_usuario / nombre
            if origen.is_dir():
                shutil.copytree(origen, config / nombre, dirs_exist_ok=True)
            elif origen.is_file():
                shutil.copy2(origen, config / nombre)
        env = dict(partida, XDG_CONFIG_HOME=str(config))
        env.setdefault("QT_QPA_PLATFORMTHEME", "kde")
    env["XDG_CACHE_HOME"] = str(cache)
    env["XDG_DATA_HOME"] = str(datos)
    # los iconos, esquemas y fuentes del usuario, por la lista de carpetas de datos: se leen, no se escriben
    resto = [p for p in (partida.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":") if p]
    propia = str(datos_del_usuario())
    env["XDG_DATA_DIRS"] = ":".join([propia] + [p for p in resto if p != propia])
    env.pop("KDE_COLOR_SCHEME_PATH", None)        # no hace nada sin pantalla y confunde: el esquema va en kdeglobals
    if casa is not None:
        Path(casa).mkdir(parents=True, exist_ok=True)
        env["HOME"] = str(casa)
    # 4.7: las cachés caras, en las del usuario (ver el docstring del módulo); lo que el entorno ya fije, se respeta
    env.setdefault("MPLCONFIGDIR", str(cache_del_usuario() / "matplotlib"))
    if env.get("HOME") and Path(env["HOME"]) != casa_del_usuario() and "TEXMFVAR" not in env:
        texmfvar = texmfvar_del_usuario()
        if texmfvar is not None:
            env["TEXMFVAR"] = str(texmfvar)
    if sin_pantalla:
        env["QT_QPA_PLATFORM"] = "offscreen"
    if graficos:
        env["QT_QUICK_BACKEND"] = "rhi"
    return env
