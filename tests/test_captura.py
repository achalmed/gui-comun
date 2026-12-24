"""4.6: `gui_comun.galeria.captura.entorno_de_captura`, el entorno común de los `capturar.py` de la familia: aislado
(preferencias, caché y datos en una carpeta temporal) pero con los iconos y esquemas del usuario a la vista."""
import os
from pathlib import Path

from gui_comun.galeria.captura import entorno_de_captura

ESQUEMA = """[General]
Name=Prueba Oscuro
[Colors:Window]
BackgroundNormal=20,20,20
ForegroundNormal=240,240,240
"""


def _mundo(tmp_path):
    usuario = tmp_path / "usuario-config"
    usuario.mkdir()
    (usuario / "kdeglobals").write_text("[General]\nfont=Inter,10\n[Colors:Window]\nBackgroundNormal=255,255,255\n", encoding="utf-8")
    return {"HOME": str(tmp_path / "casa"), "XDG_CONFIG_HOME": str(usuario), "XDG_DATA_DIRS": "/usr/share",
            "KDE_COLOR_SCHEME_PATH": "/x.colors", "PATH": os.environ.get("PATH", "")}


def test_aisla_sin_esconder_los_iconos_del_usuario(tmp_path):
    base = _mundo(tmp_path)
    env = entorno_de_captura(tmp_path / "cap", base=base)
    for clave, sub in (("XDG_CONFIG_HOME", "config"), ("XDG_CACHE_HOME", "cache"), ("XDG_DATA_HOME", "data")):
        assert env[clave] == str(tmp_path / "cap" / sub) and Path(env[clave]).is_dir()
    # la carpeta de datos real del usuario va primera en XDG_DATA_DIRS: ahí están su tema de iconos y sus esquemas
    dirs = env["XDG_DATA_DIRS"].split(":")
    assert dirs[0] == str(Path.home() / ".local" / "share") and "/usr/share" in dirs and len(dirs) == len(set(dirs))
    # el aspecto del escritorio se copia; lo que no sirve sin pantalla se quita
    assert "font=Inter,10" in (tmp_path / "cap" / "config" / "kdeglobals").read_text(encoding="utf-8")
    assert "KDE_COLOR_SCHEME_PATH" not in env
    assert env["QT_QPA_PLATFORM"] == "offscreen" and env["QT_QPA_PLATFORMTHEME"] == "kde" and "QT_QUICK_BACKEND" not in env
    # no toca el entorno de quien llama ni la configuración del usuario
    assert base["XDG_CONFIG_HOME"].endswith("usuario-config")
    assert "Prueba" not in (tmp_path / "usuario-config" / "kdeglobals").read_text(encoding="utf-8")


def test_con_esquema_y_con_graficos(tmp_path):
    base = _mundo(tmp_path)
    colors = tmp_path / "PruebaOscuro.colors"
    colors.write_text(ESQUEMA, encoding="utf-8")
    antes = os.environ.get("XDG_CONFIG_HOME")
    env = entorno_de_captura(tmp_path / "cap", esquema=colors, graficos=True, sin_pantalla=False, base=base)
    kdeglobals = (tmp_path / "cap" / "config" / "kdeglobals").read_text(encoding="utf-8")
    # los colores del esquema pedido sobre el kdeglobals del usuario (su fuente se conserva)
    assert "BackgroundNormal=20,20,20" in kdeglobals and "ColorScheme=Prueba Oscuro" in kdeglobals and "font=Inter,10" in kdeglobals
    assert env["XDG_CONFIG_HOME"] == str(tmp_path / "cap" / "config")
    assert env["QT_QUICK_BACKEND"] == "rhi" and "QT_QPA_PLATFORM" not in env
    assert os.environ.get("XDG_CONFIG_HOME") == antes          # el entorno del proceso queda como estaba
