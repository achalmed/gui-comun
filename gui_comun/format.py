"""
gui_comun/format.py — Formateo compartido de tamaños, duraciones, fechas y rutas.

Reemplaza a las TRES implementaciones divergentes de format_size que
existían en los scripts originales (awk, bash entero y Python).

4.7: `ruta_corta` y `sin_casa` (la carpeta de inicio como «~») y la redacción común de fechas y plazos
(`fecha_corta`, `hace`, `edad_legible`, `dentro_de`, `plazo_legible`, `calendario_legible`), que Waqaychay y Pichay
llevaban cada uno en su controlador.
"""

from datetime import datetime

_UNITS = ["B", "KB", "MB", "GB", "TB"]


def format_size(size_bytes: int | float | None) -> str:
    """Convierte bytes a una unidad legible con un decimal (1.5 MB)."""
    if size_bytes is None:
        return "?"
    size = float(size_bytes)
    unit = 0
    while size >= 1024 and unit < len(_UNITS) - 1:
        size /= 1024
        unit += 1
    if unit == 0:
        return f"{int(size)} B"
    return f"{size:.1f} {_UNITS[unit]}"


def format_duration(seconds: float) -> str:
    """Duración legible: 0.8 s, 1 min 05 s, 1 h 02 min."""
    if seconds < 60:
        return f"{seconds:.1f} s"
    minutes, secs = divmod(int(seconds), 60)
    if minutes < 60:
        return f"{minutes} min {secs:02d} s"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes:02d} min"


def timestamp() -> str:
    """Marca de tiempo estándar para logs y reportes."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def stamp_for_filename() -> str:
    """Marca de tiempo apta para nombres de archivo."""
    return datetime.now().strftime("%Y%m%d-%H%M%S")


# ------------------------------------------------------------------------------------------------ rutas (4.7)
def _casa(casa: str | None = None) -> str:
    import os
    return (casa if casa is not None else os.path.expanduser("~")).rstrip("/")


def ruta_corta(ruta, casa: str | None = None) -> str:
    """Una ruta como se enseña: la carpeta de inicio es «~» (`/home/x/Documentos/a.tex` → `~/Documentos/a.tex`).
    Para mostrar; para abrir o copiar se usa la ruta entera."""
    texto, casa = str(ruta or ""), _casa(casa)
    if casa and casa != "/" and (texto == casa or texto.startswith(casa + "/")):
        return "~" + texto[len(casa):]
    return texto


def sin_casa(texto: str, casa: str | None = None) -> str:
    """Un texto cualquiera (una orden, un registro) con la carpeta de inicio escrita como «~» allí donde empieza una
    ruta: `$ /home/x/bin/sync.sh --en /home/x/a` → `$ ~/bin/sync.sh --en ~/a`. No toca `/home/xy` ni `/mnt/home/x`."""
    import re
    casa = _casa(casa)
    if not casa or casa == "/" or not texto:
        return texto or ""
    return re.sub(r"(?<![\w./~-])" + re.escape(casa) + r"(?=/|$|[\s\"':=,;)\]])", "~", texto, flags=re.MULTILINE)


# ------------------------------------------------------------------------------------- fechas y plazos (4.7)
# La redacción común de «cuándo» en la familia (antes, cada studio la suya): fecha corta con el año solo si no es el
# de hoy, lo pasado («hace 3 h»), lo que falta («en 2 d») y un plazo («35 d»). Hasta dos días se cuenta en horas.
_DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
_MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
_SEMANA = {"Mon": "lunes", "Tue": "martes", "Wed": "miércoles", "Thu": "jueves", "Fri": "viernes",
           "Sat": "sábado", "Sun": "domingo"}


def instante(cuando) -> datetime | None:
    """Un `datetime` con zona local a partir de un `datetime`, una fecha ISO («2026-12-08T05:00:16-05:00», «…Z») o
    segundos desde la época; None si no se puede leer."""
    if cuando is None or cuando == "":
        return None
    try:
        if isinstance(cuando, datetime):
            return cuando.astimezone()
        if isinstance(cuando, (int, float)):
            return datetime.fromtimestamp(cuando).astimezone()
        return datetime.fromisoformat(str(cuando).replace("Z", "+00:00")).astimezone()
    except (ValueError, OSError, OverflowError):
        return None


def fecha_corta(cuando, ahora: datetime | None = None, vacio: str = "—") -> str:
    """«lun 8 dic, 05:00», y con el año si no es el de hoy («lun 8 dic 2025, 05:00»). Sin dato, `vacio`; un texto que
    no es una fecha se devuelve tal cual (antes la cadena cruda que una fecha inventada)."""
    if cuando is None or cuando == "":
        return vacio
    t = instante(cuando)
    if t is None:
        return str(cuando)
    hoy = instante(ahora) or datetime.now().astimezone()
    anio = "" if t.year == hoy.year else f" {t.year}"
    return f"{_DIAS[t.weekday()]} {t.day} {_MESES[t.month - 1]}{anio}, {t:%H:%M}"


def edad_legible(horas, nunca: str = "nunca") -> str:
    """Una edad en horas: «hace menos de 1 h», «hace 36 h» y, desde dos días, «hace 2 d». Sin dato, `nunca`."""
    if horas is None:
        return nunca
    horas = int(horas)
    if horas < 1:
        return "hace menos de 1 h"
    if horas < 48:
        return f"hace {horas} h"
    return f"hace {horas // 24} d"


def hace(cuando, ahora: datetime | None = None, nunca: str = "nunca") -> str:
    """Cuánto hace de un instante: «hace un momento», «hace 20 min», «hace 3 h», «hace 2 d». Sin dato, `nunca`; si el
    instante aún no llegó, «hace un momento» (un reloj adelantado no es noticia)."""
    t = instante(cuando)
    if t is None:
        return nunca
    pasado = ((instante(ahora) or datetime.now().astimezone()) - t).total_seconds()
    if pasado < 60:
        return "hace un momento"
    if pasado < 3600:
        return f"hace {int(pasado // 60)} min"
    return edad_legible(int(pasado // 3600))


def dentro_de(cuando, ahora: datetime | None = None) -> str:
    """Cuánto falta para un instante: «en 20 min», «en 3 h», «en 2 d». Vacío si ya pasó o no se sabe."""
    t = instante(cuando)
    if t is None:
        return ""
    falta = (t - (instante(ahora) or datetime.now().astimezone())).total_seconds()
    if falta <= 0:
        return ""
    if falta < 3600:
        return f"en {max(1, round(falta / 60))} min"
    if falta < 48 * 3600:
        return f"en {round(falta / 3600)} h"
    return f"en {round(falta / 86400)} d"


def plazo_legible(horas) -> str:
    """Un plazo o un umbral en horas: «24 h», «3 d», «35 d» (nadie piensa «840 h»)."""
    horas = int(horas)
    return f"{horas} h" if horas < 48 else f"{horas // 24} d"


def calendario_legible(calendario: str) -> str:
    """Un `OnCalendar=` de systemd en palabras: «*-*-* 05:00:00» → «cada día a las 05:00»; «Sun *-*-* 04:00:00» →
    «cada domingo a las 04:00»; «*-*-1 03:30:00» → «el día 1 de cada mes a las 03:30». Cualquier otra forma se enseña
    tal cual: mejor eso que traducirla mal."""
    c = (calendario or "").strip()
    if not c:
        return "sin calendario"
    partes = c.split()
    dia_semana = partes.pop(0) if partes and partes[0] in _SEMANA else ""
    if len(partes) != 2 or partes[1].count(":") != 2:
        return c
    fecha, hora = partes[0], partes[1][:5]
    if fecha == "*-*-*":
        return f"cada {_SEMANA[dia_semana]} a las {hora}" if dia_semana else f"cada día a las {hora}"
    trozos = fecha.split("-")
    if not dia_semana and len(trozos) == 3 and trozos[:2] == ["*", "*"] and trozos[2].isdigit():
        return f"el día {int(trozos[2])} de cada mes a las {hora}"
    return c
