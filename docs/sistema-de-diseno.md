---
tipo: doc
estado: activo
forma: explicacion
titulo: "El sistema de diseño de la familia de studios: qué es común, qué es de cada aplicación y por qué"
creado: 2026-12-24
---
# El sistema de diseño de la familia

Qué comparten las aplicaciones de escritorio que se construyen sobre `gui-comun`, qué decide cada una y con qué
fundamento. La referencia de cada componente está en `componentes.md`; el lenguaje visual de partida, en
`modernizacion-visual-kde.md`; la arquitectura, en `arquitectura-qml-kirigami.md`. Este documento es el criterio con
que se decide algo nuevo.

## 1. La postura

1. **Son programas de escritorio de KDE, no páginas.** El color, la letra, los iconos, las animaciones y el menú son
   los que el usuario eligió en Plasma. Una ventana de la familia junto a Dolphin o Kate debe parecer su hermana.
2. **El sistema da el fondo; cada aplicación, la figura.** Lo común es lo que no debe hacer pensar (dónde está el
   menú, cómo se elige, cómo se deshace, qué significa un color). Lo propio es el espacio de trabajo: la forma que
   tiene el oficio de cada programa.
3. **Densidad antes que aire.** Son herramientas de uso diario y prolongado: importa cuánto se ve sin desplazarse y
   cuánto se hace sin soltar el teclado. Nada de saludos, tarjetas decorativas ni cifras gigantes.
4. **Divulgación progresiva.** Lo frecuente está a la vista; lo ocasional, a un gesto (menú, panel plegable, paleta
   de órdenes); lo raro, en Configurar. Ninguna función se quita por simplificar: se guarda donde corresponde.
5. **Todo estado se dice dos veces**: con color y con texto o icono. El color solo no informa.

## 2. Lo que es común (y dónde vive)

| capa | qué fija | dónde |
|---|---|---|
| color | los roles de `Kirigami.Theme` (texto, tenue, acento, positivo, neutro, negativo); ningún hexadecimal | el esquema del usuario; `Diseno.colorNivel`, `Diseno.fondoNivel`, `Diseno.textoTenue`, `Diseno.acento` (§6) |
| letra | la general, la pequeña y la monoespaciada del sistema; dos tamaños derivados (cifra, titular) | `Kirigami.Theme.*Font`; `Diseno.puntosCifra`, `Diseno.puntosTitular` |
| espacio | una escala de cinco pasos y tres medidas de página | `Diseno.fino · ajustado · separacion · holgado · seccion`; `margenPagina`, `anchoLectura`, `anchoFormulario` |
| forma | un radio, dos trazos | `Diseno.radio`, `trazo`, `trazoGrueso` |
| densidad | tres altos de fila | `Diseno.altoFila("compacta" \| "normal" \| "amplia")` |
| movimiento | tres duraciones y una curva; valen 0 si el usuario apagó las animaciones | `Diseno.breve · medio · largo`, `Diseno.curva` |
| capas | cuánto se tiñe el fondo al pasar el ratón, al pulsar, en un pozo, en un borde | `Diseno.capa(alfa)`, `alfaSobre`, `alfaPulsado`, `alfaPozo`, `alfaBorde` |
| selección | cómo se marca lo elegido (tinte con marca, o bloque lleno «como Dolphin») | `EstiloSeleccion`, `FondoSeleccion` |
| ventana | menú (global o en la ventana), barra, paleta de órdenes, barra de estado, paneles plegables | `VentanaBase`, `VentanaStudio` |
| avisos | notificación de KDE; pista en la barra de estado; nunca una franja en la ventana | `Mensajes` |
| estados | vacío, cargando, error presentable, pasos de una escritura | `Kirigami.PlaceholderMessage`, `TarjetaError`, `LineaPasos` |

`Diseno` se importa aparte (`import GuiComun.Diseno`). No trae un solo valor propio de color ni de letra: da nombre a
lo que antes cada studio escribía como `smallSpacing * 2`.

## 3. Lo que decide cada aplicación

- **La distribución** (`VentanaBase` no impone ninguna): tabla con detalle, editor con vista previa, lienzo, rueda.
- **La pieza protagonista**: el grafo de Git, el visor de Ñawinchay, las muestras de color de Lliphi, el mapa de
  espacio de Filesystem. Ahí va el esfuerzo de diseño propio; el resto es el marco.
- **Su vocabulario**: los nombres de sus órdenes y de sus estados, en el idioma de su oficio.
- **Su ritmo**: una herramienta de vigilancia (Pichay, Waqaychay) se mira de un vistazo y pide medidas; un editor
  (LaTeX, Quarto) pide quietud y nada que se mueva mientras se escribe.
- **Su icono**, fuera de la ventana. Dentro no hay nombre ni logotipo.

La familia se reconoce por cómo se comporta, no por repetir una plantilla: dos aplicaciones con la misma
distribución sin que su oficio lo pida es un defecto.

## 4. De la web al escritorio

Las referencias visuales del programa de modernización son paneles web. Lo que se toma y cómo se traduce:

| en la web | en la familia | por qué |
|---|---|---|
| tarjetas de cifras (KPI) con sombra | `TiraIndicadores`: texto alineado, separado por una línea | la caja no informa; en escritorio compite con el contenido |
| minigráfico dentro de la tarjeta | `TrazoTendencia` junto a la cifra | la tendencia sin ejes, al tamaño de una palabra |
| anillo o medidor | `AnilloProgreso` (uno por vista) y `BarraMedida` (en celdas y listas) | la longitud se compara mejor que el ángulo; el anillo solo para una proporción sola |
| aviso inferior con «Deshacer» | pista con acción en la barra de estado (`mostrarPista(texto, accion)`) | deshacer sin confirmar antes; sin tapar el contenido ni romper la regla de no usar franjas |
| pestañas en píldora, filtros en píldora | `SelectorSegmentado`, `OpcionColor` | ya existen (4.2) |
| cajón lateral de detalle con velo | `PanelDetalles` acoplado, sin velo | la lista sigue visible y utilizable: visión general y detalle a la vez |
| diálogo modal centrado | `DialogoConfirmacion` solo para lo que no se deshace | lo reversible no pregunta |
| barra lateral con secciones y contadores | `PanelNavegacion` | ya existe |
| búsqueda global (⌘K) | `PaletaOrdenes` (Ctrl+K) | ya existe |
| tablero con columnas arrastrables | tabla con agrupación; el tablero solo donde el oficio son etapas | arrastrar es lento y no tiene equivalente de teclado barato |
| pasos numerados | `LineaPasos`, `PasosEscritura` | ya existen |
| esqueletos de carga | progreso en la barra de estado; la vista conserva lo anterior | en local casi nada tarda lo bastante para un esqueleto |
| saludo, avatar, marca en la cabecera | nada | no es contenido |
| modo claro u oscuro con un botón | el esquema de Plasma (y `esquemas` para elegir otro por aplicación) | es una decisión del escritorio |

## 5. Reglas para lo nuevo

1. Antes de escribir un componente en un studio, se busca en la galería (`python3 -m gui_comun.galeria`). Si dos
   studios lo necesitan, sube aquí.
2. Un componente nuevo declara su nombre accesible, se maneja con el teclado si responde al ratón, se ve en claro y
   en oscuro (dos capturas), y entra con una prueba de lo que hace.
3. Las medidas se toman de `Diseno` o de `Kirigami.Units`; los colores, de `Kirigami.Theme` o de `Diseno.colorNivel`.
4. Una animación dura `Diseno.breve`, `medio` o `largo` y explica un cambio (algo entra, se mueve, cambia de valor).
   Ninguna se repite sola ni adorna.
5. Lo que quita o cambia contenido del usuario se puede deshacer (pista con «Deshacer») o pide confirmación con sus
   consecuencias escritas. Lo que escribe en una base ajena sigue los pasos de `PasosEscritura`.
6. Un nivel («positivo», «neutro», «negativo», «activo») significa lo mismo en toda la familia: bien, atención, mal,
   en curso o elegido.

## 6. Cuando el acento se parece al color de error

Un tema puede poner de acento un rojo (Lliphi Oscuro) y entonces lo elegido, lo «activo» y el botón principal se leen
como un fallo. La regla (4.7):

- Dos colores **se confunden** si los dos tienen color (croma CIELAB de 25 o más) y sus tonos distan menos de 25°.
  La mide `distanciaTono(a, b)` de `GuiComun/colores.js`; la consultan `Diseno` y `EstiloSeleccion`.
- Si el acento se confunde con `negativeTextColor`, el tinte y la marca de la selección, el nivel «activo»
  (`Diseno.colorNivel`, `fondoNivel`) y `BotonPrincipal` usan el color del texto. El nivel «negativo» sigue siendo el
  único rojo de la ventana.
- El bloque lleno «como Dolphin» no cambia: ahí el usuario pidió el color de su tema.
- `VentanaBase.acentoSeguro: false` lo apaga para una aplicación cuyo oficio es enseñar el tema (Lliphi Studio).

El texto secundario que hay que leer usa `Diseno.textoTenue` (el texto al 72 %), que da 4,5:1 o más sobre el fondo en
claro y en oscuro; `disabledTextColor` queda para lo deshabilitado.

## 7. Lo que queda abierto

- La densidad se ofrece (`Diseno.altoFila`), pero `TablaDatos` aún no la toma de una preferencia común.
- Arrastrar y soltar entre paneles y la disposición de paneles guardada por aplicación siguen siendo de cada studio.
