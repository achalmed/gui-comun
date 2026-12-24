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
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path

from .esquema import entorno_con_esquema

# lo que da el aspecto del escritorio, copiado a la configuración temporal cuando no se pide un esquema
_ASPECTO = ("kdeglobals", "kcminputrc", "kwinrc", "Kvantum", "fontconfig")


def datos_del_usuario() -> Path:
    """La carpeta de datos real del usuario (donde están sus iconos y esquemas), aunque `XDG_DATA_HOME` ya esté cambiada."""
    return Path.home() / ".local" / "share"


def entorno_de_captura(carpeta: str | Path, esquema: str | Path | None = None, *, sin_pantalla: bool = True,
                       graficos: bool = False, base: dict[str, str] | None = None) -> dict[str, str]:
    """El entorno de un proceso que captura una ventana de la familia.

    `carpeta`: temporal, de quien llama (se crean dentro `config`, `cache` y `data`). `esquema`: un `.colors`; sin él, el
    del escritorio. `graficos`: pide el renderizador `rhi` de Qt Quick, con el que los gráficos de QuickCharts se dibujan
    sin pantalla (más lento; solo para las vistas con gráficos). `base`: el entorno de partida (por omisión, el actual)."""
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
    if sin_pantalla:
        env["QT_QPA_PLATFORM"] = "offscreen"
    if graficos:
        env["QT_QUICK_BACKEND"] = "rhi"
    return env
