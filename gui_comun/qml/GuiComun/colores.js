// colores.js — medidas de color sin Kirigami (4.7): contraste de WCAG y distancia de tono en CIELAB. Las usan `Diseno`
// (con los colores de Kirigami.Theme) y `EstiloSeleccion` (que no puede importar Kirigami) para decidir lo mismo con
// la misma cuenta. Los colores llegan como `color` de QML (r, g, b, a de 0 a 1).
.pragma library

function lineal(u) { return u <= 0.04045 ? u / 12.92 : Math.pow((u + 0.055) / 1.055, 2.4) }

// la luminancia relativa de WCAG 2 (0 negro, 1 blanco)
function luminancia(c) { return 0.2126 * lineal(c.r) + 0.7152 * lineal(c.g) + 0.0722 * lineal(c.b) }

// `encima` (con su alfa) pintado sobre `fondo` opaco
function sobre(encima, fondo) {
    const a = encima.a
    return Qt.rgba(encima.r * a + fondo.r * (1 - a), encima.g * a + fondo.g * (1 - a), encima.b * a + fondo.b * (1 - a), 1)
}

// la razón de contraste de WCAG 2 entre un texto (con su alfa) y su fondo: de 1 a 21; el texto normal pide 4,5
function contraste(texto, fondo) {
    const a = luminancia(sobre(texto, fondo)), b = luminancia(fondo)
    return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
}

// CIELAB (D65) de un color sRGB: [L*, a*, b*]
function lab(c) {
    const r = lineal(c.r), g = lineal(c.g), b = lineal(c.b)
    const f = t => t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116
    const x = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047)
    const y = f(0.2126 * r + 0.7152 * g + 0.0722 * b)
    const z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)]
}

function croma(c) { const l = lab(c); return Math.hypot(l[1], l[2]) }

// los grados que separan el tono de dos colores (0 a 180); 180 si alguno es un gris (sin croma no hay tono)
const cromaMinimo = 25
function distanciaTono(a, b) {
    const p = lab(a), q = lab(b)
    if (Math.hypot(p[1], p[2]) < cromaMinimo || Math.hypot(q[1], q[2]) < cromaMinimo) return 180
    const d = Math.abs(Math.atan2(p[2], p[1]) - Math.atan2(q[2], q[1])) * 180 / Math.PI
    return d > 180 ? 360 - d : d
}

// dos colores se leen como el mismo (un acento rojo y el color de los errores) si su tono dista menos de 25°
const umbralTono = 25
function seConfunden(a, b) { return a.a > 0 && b.a > 0 && distanciaTono(a, b) < umbralTono }
