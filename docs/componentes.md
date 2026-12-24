---
tipo: doc
estado: activo
forma: referencia
titulo: "Componentes de GuiComun 3.x: qué es cada uno, sus propiedades y señales, y la API Python que los alimenta"
creado: 2026-11-01
---
# Componentes de GuiComun (3.2)

La referencia del módulo QML `GuiComun` (`gui_comun/qml/GuiComun/`) y del núcleo Python que lo alimenta. **3.0**: la
ventana deja de imponer distribución (`VentanaBase`, y `VentanaStudio` como una distribución más), la aplicación es una
`QApplication` (el diálogo de archivos de KDE; ver `integracion-kde.md`), y hay errores presentables, estados de
operación con confirmación redactada y la integración con el escritorio (abrir, mostrar en Dolphin, abrir carpeta). **3.1** promueve lo que los studios
repetían tras la reingeniería: el editor (`EditorTexto`, `BarraBuscarReemplazar`), el visor PDF (`VistaPdf`), la lista de
problemas (`ListaErrores`), la diferencia lado a lado (`VistaComparacion`), los pasos de una escritura
(`PasosEscritura`, `LineaPasos`), el gráfico científico (`GraficoXY`, `PaletaCategorica`), `EtiquetaNivel`, el
proveedor de miniaturas y el orden por cabecera de `ArbolDatos`. La anatomía
y la justificación están en `arquitectura-qml-kirigami.md` §4–5 y en `git-studio/docs/rediseno.md` §4–7; la galería
(`python3 -m gui_comun.galeria`) muestra cada pieza con datos de muestra. Regla de todo el módulo: **cero colores,
fuentes, radios o sombras propios** (`Kirigami.Theme`, `Kirigami.Units`), cada control sin texto declara
`Accessible.name`, y **ningún nombre ni logotipo de la aplicación dentro de la ventana**.

## 1. QML

### VentanaBase (3.0)

`Kirigami.AbstractApplicationWindow` que aporta solo lo común y deja el contenido libre: lo que se declara dentro
(con `anchors.fill: parent`) va bajo los mensajes y a todo lo ancho; `header` y `footer` quedan libres. Trae la barra
de menú generada desde `acciones.menus` (la única que registra atajos), la paleta de órdenes (Ctrl+K y la acción
`ventana.paleta`), `Mensajes`, un `DialogoError` sobre `errores` (se abre solo cuando llega un error), un
`DialogoConfirmacion` (se abre cuando una acción emite `confirmacionPedida`), «Acerca de», el `dialogoAjustes` del
studio, pantalla completa y la geometría en `QSettings` (`claveAjustes`, por omisión `ventana`). Atiende
`ventana.pantalla_completa`, `ventana.paleta`, `ventana.translucida` (4.3), `app.ajustes`, `app.acerca`, `app.salir`. Con las tareas que declaran su
operación, notifica el éxito (escritura, instalación, publicación, eliminación) y, aparte, la verificación correcta (la
fallida llega como error presentable).

| propiedad | tipo | qué es |
|---|---|---|
| `acciones` · `tareas` · `consola` | objetos Python | el registro, las tareas, la consola |
| `errores` · `escritorio` | objetos Python | por omisión los de `Aplicacion` (`aplicacionStudio.errores`, `.escritorio`) |
| `descripcion` · `autor` · `sitio` | `string` | «Acerca de» |
| `dialogoAjustes` | `DialogoAjustes` | lo abre `app.ajustes` |
| `claveAjustes` | `string` | el grupo de `QSettings` de la geometría |
| `conMenu` · `notificarTareas` | `bool` | la barra de menú visible (true) · los avisos de éxito y verificación (true) |
| `mensajes` | `Mensajes` | dónde van los mensajes (el de la base; `VentanaStudio` pone los suyos sobre el centro) |
| `paleta` · `confirmacion` · `dialogoError` | componentes | la paleta, el diálogo de confirmación, el de errores |
| `contenido` (por omisión) · `zonaContenido` | `Item` | lo que el studio declara dentro · su contenedor |
| `translucidez` · `translucida` (4.3) | objeto · `bool` | `aplicacionStudio.translucidez` y si la ventana es translúcida ahora |
| `menuGlobal` · `barraGlobal` (4.4) | `bool` · objeto | si los menús van al menú global de Plasma · su `Labs.MenuBar` |

4.3, **translúcida y desenfocada como Dolphin** cuando Kvantum lo pide (`gui_comun.translucidez`): el color de la
ventana a la opacidad del tema (`1 - reduce_window_opacity/100`), con KWin desenfocando lo de detrás; la barra de menú y
las `QQC2.ToolBar` de `header`/`footer` con el fondo del estilo pasan a `FondoVentana` (se ve la única capa
translúcida); un fondo propio de una barra no se toca. Las zonas de lectura (`colorSet: View` con su fondo: tablas,
árbol, editor, visor PDF, consola) siguen opacas. La acción `ventana.translucida` (Ver, Ctrl+K) la apaga para toda la
familia y al momento; deshabilitada si el escritorio no la permite.

Funciones: `confirmar(peticion, alAceptar)` (una confirmación ad hoc: `{titulo, consecuencias, operacion,
operacionTexto, textoAceptar, icono, destructiva}`), `error(descripcion, causa, recurso, accion, detalle)`,
`notificar(texto, tipo, acciones)`, `existe(nombre)`.

### VentanaStudio

4.7: en estrecho el panel de detalles (un cajón) arranca cerrado y se cierra al estrechar; al ensanchar vuelve como
estaba (`detallesAbiertosAlEstrechar: true` da lo de antes). `inferiorDisponible`: la vista dice si tiene panel
inferior (`inferiorVisible`; la orden `ventana.inferior` se deshabilita). `estadoExtra`: controles propios en la barra
de estado.

3.0: una distribución sobre `VentanaBase` (la de Dolphin y Kate), con la misma API que en 2.x. Barra de herramientas
con `acciones.barra`, `herramientasExtra` (p. ej. un `Kirigami.SearchField`), los conmutadores de los tres paneles y el
menú completo; `SplitView` vertical (espacio de trabajo · panel inferior) con otro horizontal (navegación · centro ·
detalles); barra de estado. Visibilidad de paneles y posición de los divisores en `QSettings`. Lo demás (menú, paleta,
«Acerca de», ajustes, errores, confirmaciones, geometría) lo pone la base. Un studio cuya disciplina pide otra cosa
(un editor con su visor, un lienzo, un catálogo) usa `VentanaBase`.

| propiedad | tipo | qué es |
|---|---|---|
| (las de `VentanaBase`) | | `acciones`, `tareas`, `consola`, `descripcion`, `autor`, `sitio`, `dialogoAjustes`, `claveAjustes`… |
| `navegacion` · `centro` · `detalles` · `inferior` | `Item` | lo que va en cada ranura (cualquier `Item`; los componentes de abajo encajan) |
| `resumen` · `contexto` | `string` | la barra de estado: izquierda y derecha |
| `descripcion` · `autor` · `sitio` | `string` | «Acerca de» |
| `dialogoAjustes` | `DialogoAjustes` | lo abre `app.ajustes` |
| `mostrarNavegacion` · `mostrarDetalles` · `mostrarInferior` | `bool` | el estado de los paneles (recordado; F9 · F11 · F4) |
| `abrirInferiorAlEmpezarTarea` | `bool` | abre el panel inferior cuando `tareas` arranca algo (como Kate) |
| `anchoEstrecho` (900) · `anchoMedio` (1200) · `estrecha` · `media` | `int` · `bool` | con menos de `anchoEstrecho`, la navegación se pliega a iconos y los detalles se abren como hoja sobre la tabla |
| `mensajes` | `Mensajes` | `ventana.mensajes.mostrar(texto, tipo, acciones)` (sobre el centro) |
| `paleta` | `PaletaOrdenes` | `paleta.abrir("texto")` |

La ventana atiende `ventana.navegacion`, `ventana.detalles` y `ventana.inferior` (y la base, el resto; las registra
`Acciones.estandar()`); el studio puede escucharlas también.

### PanelNavegacion

4.7: por fila, `estado` (`"positivo" | "neutro" | "negativo" | "activo"`: el color del contador y un icono de estado,
`iconoEstado` para cambiarlo, `estadoTexto` para el lector de pantalla); `nivel` sigue siendo la sangría.
`asignarActual: false` emite `elegida(nombre)` sin cambiar `actual` (el studio decide si se cambia de vista).

`secciones: [{titulo, filas: [{nombre, texto, icono, contador, nivel, ancestros, plegable}]}]`, `actual` (nombre),
`plegado` (solo iconos), `anchoPreferido` (13 unidades) · `anchoMinimo` (9). Señal `elegida(nombre)`.
Árbol (4.1): `nivel` sangra la fila; `ancestros` (los `nombre` de las filas de arriba, del más alto al más cercano)
la esconde mientras alguno esté plegado; `plegable` le pone la flecha (clic en ella: desplegar o plegar; elegir la fila
también la despliega; → y ← con el foco en ella). Una fila escondida que pasa a `actual` despliega sus ancestros.
`abiertos` (nombre → true), `alternar(nombre)`, `fijarAbierta(nombre, abrir)`. Sin esos campos, la lista de siempre.
El contenido deja sitio a la barra de desplazamiento (los contadores no quedan debajo).

### TablaDatos

`TableView` + `HorizontalHeaderView` sobre un `QAbstractTableModel` (o `ModeloFiltrado`). Roles que entiende:
`display` (texto), `nivel` (`positivo` · `neutro` · `activo` · `negativo` · `inactivo`; color solo en las columnas
`semantica`), `habilitado` (falso atenúa la fila), `icono` (en las columnas `conIcono`).

`columnas: [{ancho (unidades; 0 = estira), minimo, alinear, mono, semantica, conIcono, visible, estrecho, secundaria,
lineas (4.1: hasta tantas líneas; la fila crece lo justo), cortarTras (4.1: dónde se prefiere partir, p. ej. "/")}]`;
`altoFila` (1,7 unidades); `umbralEstrecho` (50 unidades: bajo él se ocultan las `estrecho`); `columnaOrden` ·
`descendente`; `menuContextual` (un `Menu`, p. ej. `MenuAcciones` sin atajos); `mensajeVacio` · `iconoVacio`;
`seleccion` (`ItemSelectionModel`), `filaActual`, `filas`; `claveAjustes` (2.1: con ella, los anchos de columna que
el usuario arrastró se recuerdan en QSettings, grupo `tablas/<clave>`). Señales: `ordenar(columna, descendente)`,
`activada(fila)` (doble clic o Intro), `suprimir()` (Supr), `filaActualCambiada(fila)`, `seleccionCambiada()`.
Funciones: `filasSeleccionadas()`, `seleccionarTodo()`, `invertirSeleccion()`, `seleccionarFila(fila, limpiar)`,
`mostrarColumna(c, visible)`, `fijarAncho(c, ancho)` (negativo: el de la definición), `restablecerAnchos()`.
Selección por filas como en una lista (4.1: el clic elige la fila entera; Ctrl añade o quita; Mayús y Mayús+↑/↓, el tramo; `clicEnFila(fila, modificadores)`; la fila bajo el ratón, con el tinte del tema); columnas redimensionables arrastrando el asa del borde derecho de su cabecera
(4.1; doble clic en el asa la devuelve a su ancho); clic derecho en la cabecera: restablecer los anchos y mostrar u
ocultar columnas (la primera no se oculta). `nivelesBorde` (4.1): los `nivel` que se pintan además en el borde
izquierdo de la fila con su color de estado, también con la fila elegida (Huella: `["negativo", "neutro"]`); vacío por
omisión, sin borde; `anchoBorde`.

### ArbolDatos (2.1)

`TreeView` de Qt Quick + `HorizontalHeaderView` sobre cualquier `QAbstractItemModel` jerárquico con los roles de
`TablaDatos` (`display`, `nivel`, `icono`, `habilitado`), p. ej. `modelos.ModeloArbol`. Mismas `columnas`
(`ancho`, `minimo`, `alinear`, `mono`, `semantica`, `conIcono`, `visible`, `estrecho`, `secundaria`), `altoFila`,
`umbralEstrecho`, `menuContextual`, `mensajeVacio` · `iconoVacio`, `seleccion`, `filaActual`, `filas`; además `raiz`
(un `QModelIndex` que acota la vista: el explorador de carpetas) y `expandirAlCargar` (niveles que se expanden solos
al poner el modelo; −1 todos). Señales: `activada(indice)` (doble clic o Intro; el `QModelIndex`), `suprimir()`,
`filaActualCambiada(fila)`, `seleccionCambiada()`. Funciones: `indiceDe(fila)`, `indiceActual()`, `expandirTodo(niveles)`,
`contraerTodo()`, `expandir(fila)` · `contraer(fila)` · `alternar(fila)`, `filasSeleccionadas()`,
`indicesSeleccionados()`, `seleccionarTodo()`, `seleccionarFila(fila, limpiar)`, `mostrarColumna(c, visible)`. La
flecha de la primera columna expande con el ratón; ← y → con el teclado (← en una fila contraída sube al padre). 3.1:
`ordenable` (un clic en la cabecera ordena cada nivel por esa columna; el segundo, al revés), `columnaOrden`,
`descendente`, `ordenarPor(columna, descendente)` (llama a `modelo.ordenar` si el modelo lo tiene) y señal
`ordenar(columna, descendente)`.

### PanelDetalles

`titulo`, `subtitulo`, `icono`, `accionesCabecera` (lista de `Accion`: botones de icono), `pestanas:
[{titulo, contador, visible}]`, `pestanaActual`; los hijos son las páginas, en el orden de las pestañas (una pestaña
con `visible: false` conserva su índice: su página sigue siendo el hijo de esa posición); `mensajeVacio` cuando no hay
título; `anchoPreferido` (24) · `anchoMinimo` (18). 2.4: cambiar un contador o la visibilidad no recrea los botones ni
mueve `pestanaActual`; si la actual pasa a oculta, salta a la primera visible.

### PanelInferior

`consola` (`Consola`): pestañas Salida (`consola.salida.texto`, con `ResaltadoSalida` de `org.kde.syntaxhighlighting`,
`definicion` «Bash») y Registro (`consola.registro.textoConHora`); `extras: [{titulo, componente}]` añade pestañas
(la tabla de resultados por repo de Git Studio); `altoPreferido` (9) · `altoMinimo` (5); señal `cerrar()`;
funciones `mostrarSalida()`, `mostrarRegistro()`, `mostrarExtra(i)`.

### BarraEstado

4.7: `extra` (los controles que el studio declare, a la derecha del resumen; `conExtra`).

`resumen`, `contexto`, `tareas` (muestra nombre · elemento, barra de progreso y cancelar mientras hay tarea);
señal `progresoPulsado()` (la ventana abre el panel inferior). 4.1: `mensajes` (por omisión, los de su ventana,
`ApplicationWindow.window.mensajes`) y `pista` (la de esos mensajes), que ocupa el lugar del contexto mientras dura;
`textoDerecha`, lo que se ve a la derecha.

### Mensajes

`mostrar(texto, tipo, acciones)` con `tipo` ∈ `informacion` · `positivo` · `aviso` · `error` y `acciones:
[{texto, icono, ejecutar}]`; `limpiar()`; `cuantos`. Solo para lo que exige atención. Desde 4.1, un aviso **sin
acciones** va a las notificaciones del escritorio (`notificador`, `gui_comun.notificaciones`: KDE Plasma, con el nombre
y el icono del studio; información y éxito transitorios, cada uno reemplaza al anterior; el error queda en el
historial). Con acciones, o sin escritorio (offscreen, `GUI_COMUN_SIN_NOTIFICACIONES=1`), se muestra en línea.

4.1: `tipo` `"pista"` (o `mostrarPista(texto)`): lo efímero («elige primero un modelo», «ruta copiada») va a la
propiedad `pista`, que `BarraEstado` muestra durante `duracionPista` (6000 ms) y luego se borra; ni notificación ni
mensaje en línea. Un studio no arma su propio `Timer`; desde Python basta emitir su `aviso(texto, "pista")` hacia
`mostrar`. `notificarConAcciones(texto, tipo, acciones)`: un aviso **con** botones en las notificaciones de Plasma
(«Informe guardado» → «Abrir»); el que se pulse allí corre su `ejecutar`; sin escritorio, en línea como `mostrar`.

### PaletaOrdenes

`acciones`; `abrir(texto)`. Pide `acciones.buscar(texto)` (difusa) y ejecuta `acciones.ejecutar(nombre)`. Las fuentes
dinámicas (`Acciones.anadir_fuente`) entran en la misma lista (ir a un repositorio, abrir un informe).

### DialogoAjustes

`Kirigami.Dialog` con `modulos: [{titulo, icono, pagina (Component)}]`; cada página puede declarar `function guardar()`,
que se llama al aceptar o aplicar; señal `guardado()`. Páginas con `FormCard`.

### CampoRuta (2.1; 3.0)

Un `TextField` con su botón de elegir: `texto`, `carpeta` (verdadero: `ElegirCarpeta`; falso: `ElegirArchivos` con
`filtros`, o `GuardarComo` con `guardar: true`), `carpetaInicial` (3.0: donde abre el diálogo si el campo está vacío),
`titulo`, `marcador`, `nombreAccesible`; señal `aceptada(texto)` (Intro o el diálogo); funciones `abrir()`,
`enfocar()`, `poner(ruta)`; `campoTexto` es el campo. 3.0: las rutas con espacios o «#» vuelven bien (antes «%20»).

### ElegirArchivos · ElegirCarpeta · GuardarComo (3.0)

El diálogo de archivos del escritorio (el de KDE con la `QApplication` de `Aplicacion`; `integracion-kde.md`), nunca un
explorador propio. Hablan en **rutas locales**, no en URL.

| componente | propiedades | funciones y señales |
|---|---|---|
| `ElegirArchivos` (`FileDialog`) | `titulo`, `filtros` (`["Documentos PDF (*.pdf)"]` o `[{nombre, patrones: ["*.pdf"]}]`), `conTodos` (añade «Todos los archivos (*)»; true), `carpetaInicial`, `multiple` | `abrir(carpeta)`; `elegidos(rutas)`, `elegido(ruta)` (la primera), `cancelado()` |
| `ElegirCarpeta` (`FolderDialog`) | `titulo`, `carpetaInicial` | `abrir(carpeta)`; `elegida(ruta)`, `cancelado()` |
| `GuardarComo` (`FileDialog` en modo guardar) | `titulo`, `filtros`, `conTodos` (false), `carpetaInicial`, `nombreSugerido`, `sufijo` (la extensión si el usuario no escribe ninguna) | `abrir(carpeta, nombre)`; `elegido(ruta)`, `cancelado()` |

El diálogo de KDE pregunta antes de sobrescribir. `rutas.js` (en el módulo, `import "rutas.js" as Rutas` desde dentro)
convierte: `deUrl`, `aUrl`, `carpetaDe`, `nombreDe`, `filtros(lista, conTodos)`, `lista(urls)`.

### TarjetaError · DialogoError (3.0)

4.7: el recurso se enseña con la carpeta de inicio como «~» (`recursoTexto`); se abre y se copia la ruta entera.

`TarjetaError`: un error presentable — `error` (`{descripcion, causa, recurso, accion, detalle, nivel}`, el mapa de
`Errores`; cada parte también suelta), el icono del nivel (`error` · `aviso` · `informacion`), la descripción como
título, «Causa probable», «Afecta a» (el recurso, con «Mostrar en Dolphin» si es una ruta que existe y «Copiar la
ruta»), «Qué hacer», el detalle técnico desplegable (`detalleAbierto`) y «Copiar todo»; `escritorio`, `conIcono`. Cabe
dentro de una página (el trabajo fallido de una cola).

`DialogoError` (`Kirigami.Dialog`): la cola de `errores` (por omisión `aplicacionStudio.errores`), uno detrás de otro
(«Error (1 de 3)», «Siguiente», «Descartar todos»); se abre solo al llegar un error (`abrirSolo`); al cerrarlo descarta
el que se veía. `VentanaBase` ya trae uno.

### DialogoConfirmacion (3.0)

`Kirigami.Dialog` para las operaciones de riesgo: el icono, el estado («Publicación · no se puede deshacer desde aquí»
en las eliminaciones), las consecuencias redactadas y el botón que dice qué hace («Publicar el sitio»); el foco empieza
en Cancelar. `acciones`, `peticion`; `pedir(peticion, alAceptar)`: sin `alAceptar`, al aceptar llama a
`acciones.confirmar(peticion.nombre)`; señal `aceptada(nombre)`. `VentanaBase` ya trae uno y lo abre con
`acciones.confirmacionPedida`.

### VistaTexto (2.2)

Texto de solo lectura con mensaje de vacío: `texto`; `markdown` (verdadero: `MarkdownText`, fuente del sistema, líneas
ajustadas, los enlaces abren fuera; falso: monoespaciado, sin partir líneas) y `definicion` (la de KSyntaxHighlighting
que resalta el texto plano: «Bash», «Diff», «JSON», «Markdown»…; vacía, sin resaltar; 3.1: con el tema de
KSyntaxHighlighting claro u oscuro según el fondo; si el módulo `org.kde.syntaxhighlighting` falta, texto plano); `ajustarLineas`; `mensajeVacio` · `iconoVacio`; `nombreAccesible`;
`area` es el `TextArea`. El centro de una vista de documento o la pestaña de lectura de un panel de detalles.

### ListaDiagnosticos (2.3)

La lista de errores y avisos de una herramienta sobre un modelo de lista con los roles `nivel` (`error` · `aviso` ·
`informacion` · `tipografia` · otro), `mensaje`, `archivo`, `linea` (número; 0 o vacío, sin línea) y, opcional,
`detalle` (p. ej. `modelos.ModeloLista`): `modelo`; cada fila con el icono y el color semántico de su nivel, el
mensaje en varias líneas y «archivo · línea n» debajo; `mensajeVacio` · `iconoVacio`; `nombreAccesible`;
`menuContextual`; `filaActual`, `filas`, `vista`. Señales: `activada(fila)` (Intro o doble clic: «ir a»),
`filaActualCambiada(fila)`. Funciones: `seleccionarFila(fila)`, `iconoDe(nivel)`, `colorDe(nivel)`,
`textoNivel(nivel)`. La pestaña Problemas de LaTeX Studio.

### Grafico (2.6)

Un gráfico de líneas o de barras sobre `org.kde.quickcharts`: `series` (`[{nombre, y}]`, todas con el mismo número de
valores: QuickCharts posiciona cada valor por su índice, así que quien lo usa remuestrea sus curvas sobre una rejilla
común de x), `etiquetasX` (repartidas de izquierda a derecha), `xMinimo` · `xMaximo` (sitúan puntos, equilibrio y
marcas), `yMinimo` · `yMaximo` (el rango que se dibuja), `barras` (`{categorias, valores}`, en vez de líneas),
`puntos` (`[{x, y, etiqueta}]`), `equilibrio` (`{x, y, etiqueta}`), `marcas` (`[{x, etiqueta}]` o `[{y, etiqueta}]`:
líneas verticales u horizontales), `etiquetaX` · `etiquetaY`, `anotacion`, `conLeyenda`; `imagen` (un PNG: se muestra
si falta el módulo o con `preferirImagen`), `mensajeVacio` · `iconoVacio`, `nombreAccesible`; `hayModulo`, `hayDatos`,
`conImagen`. Los colores de las series salen de `ColorGradientSource` sobre `Kirigami.Theme.highlightColor` (la paleta
de QuickCharts), las barras del acento y el resto de `Kirigami.Theme`. Sin pantalla, la plataforma `offscreen` elige el
renderizador por software, que no dibuja los materiales de QuickCharts: una captura necesita `QT_QUICK_BACKEND=rhi`.
La pestaña Resultados de Simuladores Studio.

### PaginaFormulario (2.7)

Un `Kirigami.FormLayout` generado desde `campos` (`[{clave, etiqueta, tipo, defecto, opciones, minimo, maximo, ayuda,
obligatorio, marcador}]`, la ficha de una herramienta) con un control por `tipo`: `texto` (y cualquier tipo
desconocido), `multilinea`, `entero` (`SpinBox` con `minimo` y `maximo`), `decimal`, `opcion` (`ComboBox` sobre
`opciones`: `[valor, etiqueta]` o valores sueltos), `casilla`, `clave` (contraseña), `color` (muestra, campo y
`ColorDialog`), `ruta` y `carpeta` (`CampoRuta`); la ayuda debajo de cada campo y el asterisco de lo obligatorio.
`valores` es lo escrito, sin los vacíos (quien lo usa pone el valor por omisión: `Parametro.convertir` del motor de
Raphi); `valor(clave)` (lo escrito o el `defecto`), `fijar(clave, valor)`, `poner(mapa)`, `restablecer()`; señal
`cambiado(clave, valor)`; `nombreAccesible`, `mensajeVacio`, `nCampos`, `formulario` (el `Kirigami.FormLayout` de dentro; la raíz es un `ColumnLayout`). Cambiar `campos` vacía los valores. La pestaña
Opciones de Raphi Studio.

### VistaComparacion (3.1)

La diferencia de un archivo lado a lado, como Meld o Sublime Merge (une las copias de Git, Dotfiles y Lliphi):
`diferencia` (lo que da `gui_comun.diferencias.analizar` o `comparar`, como diccionario o como objeto con las mismas
claves: `ruta`, `filas`, `trozos` (lista o número), `anadidas`, `quitadas`, `binario`, `vacia`, `recortado` y, si las
hay, `nuevo`, `izquierda` · `derecha` (qué es cada lado) y `notas`); `accionesTrozo` (`[{clave, texto, icono,
accesible, noEnNuevo}]`: los botones de la cabecera de cada trozo) → señal `trozoPedido(clave, trozo)`;
`seleccionable` (un clic elige una línea cambiada; Ctrl suma, Mayús un rango) con `filasElegidas` (índices de
`filas`), `limpiarSeleccion()` y señal `seleccionCambiada()`; `mensajeVacio`, `nombreAccesible`; `cifrasEnColor`
(4.1, verdadero: «+n −m» de la cabecera en los colores de estado; falso, tenues como antes). Lo quitado y lo
añadido con los fondos semánticos del tema. Git la usa para preparar trozos y líneas sueltas
(`diferencias.parche_de_lineas`), Dotfiles y Lliphi para comparar.

### EditorTexto · BarraBuscarReemplazar (3.1)

`EditorTexto` es un archivo abierto (de LaTeX Studio, que Quarto copió): `controlador` (`gui_comun.editor.
ControladorEditor`), `ruta`, `definicion` (KSyntaxHighlighting, con su tema claro u oscuro según el fondo),
`soloLectura`, `ajustarLineas`, `tamanoLetra` (0: la monoespaciada del tema), `conNumeros`; `completar` (función
`(textoAntes, forzado) → {tipo, prefijo, elementos: [{texto, detalle, insertar, cierre}]}`) y `disparaCompletado`
(`(textoAntes, tecla) → bool`) para un autocompletado propio; `modificado` (compara con el texto leído: abrir no
marca nada), `original`, `lineaActual`, `columnaActual`, `area`. Funciones: `cargar()`, `recargarDesdeDisco()`,
`guardar(forzar)` (→ "" · «externo» · error; solo lo llama la acción del studio), `irALinea(n, columna)`,
`seleccionar(a, b)`, `comentar()` (el comentario del lenguaje), `abrirSugerencias(forzado)`. Señales: `ctrlClic(linea,
columna)` (SyncTeX en LaTeX), `guardado()`. `BarraBuscarReemplazar { editor }` busca y reemplaza en el editor con expresiones
regulares de Python (`controlador.buscar`, `controlador.reemplazar`, posiciones UTF-16): `abrir(reemplazar)`,
`cerrar()`, `siguiente()`, `anterior()`; señal `reemplazados(n)`. Cada reemplazo se deshace con Ctrl+Z.

Desde 4.5, apagado por omisión: `autocierre` y `cierresExtra`, `autosangria`, `resaltarLinea`, `resaltarPareja`,
`conMarcadores`, `avisos` (`{linea: "error" | "aviso"}`, lo que da `Comprobacion.lineas`) y la señal `zoomPedido(paso)`.

### OrdenesEditor · PanelBusqueda · PanelSimbolos · DialogoTexto · DialogoAnalisis · DialogoFragmentos (4.5)

`OrdenesEditor { espacio; controlador; fragmentos }` atiende en QML las peticiones de `acciones_edicion`:
`atender(nombre, datos) → bool` va al principio del `onPedir` del studio (true: ya está hecho); `operar(op, argumento)`
aplica una operación al editor actual y `operarEn(rutas, op, argumento, hecho)`, a varios archivos: los abre y los deja
**sin guardar**. `espacio` es el `Item` con `editorActual`, `abrir(ruta, linea)` y `editorDe(ruta)`. Señales:
`buscarProyecto(texto)`, `zoom(paso)`, `aviso(texto, tipo)`.

`PanelBusqueda { controlador; abiertos }` (de `busqueda.BusquedaArchivos`; `abiertos` da los textos sin guardar) y
`PanelSimbolos { controlador }` (de `simbolos.Simbolos`; señal `elegido(orden)`) son paneles. `DialogoTexto.pedir({titulo,
etiqueta, valor, aceptar, explicacion}, funcion)` pide una línea de texto.

### PestanasArchivos · DialogoCambiosSinGuardar (4.2)

`PestanasArchivos { controlador }` son las pestañas de los archivos abiertos de un `ControladorEditor` (las de LaTeX
Studio; Quarto tenía la misma copia): «● » delante de un archivo modificado, el candado en uno de solo lectura, la ruta
en la ayuda y la × de cerrar, visible al pasar el ratón y siempre en la activa (ocupa su sitio, la pestaña no cambia de
ancho); el clic central también cierra. No cierra nada por su cuenta: señal `cerrarPedido(ruta)` (y `elegido(ruta)` al
elegir una); Ctrl+W es la acción del studio, `atajoCerrar` solo lo nombra en la ayuda. La TabBar vive en un `Loader`
(el estilo de KDE falla con una vacía): sin archivos, `hayAbiertos` es falso y no ocupa nada.
`DialogoCambiosSinGuardar` pregunta «Guardar», «Descartar» o «Cancelar» antes de cerrar algo modificado:
`pedir(nombres, alGuardar, alDescartar)` (un nombre o una lista), señales `guardar()` y `descartar()`; `explicacion`,
`textoGuardar`, `textoDescartar`. No guarda ni cierra: quien guarda decide qué pasa si guardar falla.

### VistaPdf (3.1)

Un PDF integrado (de LaTeX Studio; Raphi y Quarto lo necesitaban): `visor` (`gui_comun.visor_pdf.VisorPdf`, obligatorio),
`miniaturas`, `mensajeVacio` · `explicacionVacia`, `barraExtra` (botones propios: `barraExtra: [QQC2.ToolButton {…}]`);
`paginaActual`; `irA(pagina, yPuntos)`; señal `dobleClic(pagina, x, y)` en puntos. Con el módulo `QtQuick.Pdf`
(`qml6-module-qtquick-pdf`), cada página la pinta Qt; sin él (o con `GUI_COMUN_VISOR=pdftoppm`), `pdftoppm` la
renderiza por demanda. Zoom con Ctrl+rueda, ajustar al ancho, recargar conservando la página, abrir con su aplicación
(`studio.escritorio`). El blanco del papel es del documento, no de la interfaz. SyncTeX es de LaTeX: su controlador
hereda de `VisorPdf` (Python) y conecta `dobleClic`; la marca, `visor.marcarRecuadro(pagina, x, y, ancho, alto)`.
**3.2, con QtPdf** (sin el módulo no aparece nada de esto): arrastrar selecciona texto (`textoSeleccionado`; Ctrl+C,
Ctrl+A, Esc; `copiarSeleccion()`), el clic derecho abre un menú (copiar, seleccionar la página, `textoPunto` →
`dobleClic`, buscar), los enlaces del PDF se siguen (internos: su página; externos: `visor.abrirEnlace`, solo web y
correo) y `buscarEnPdf()` abre la barra de búsqueda (Intro, Mayús+Intro, Esc; `resultado(paso)`, `cerrarBusqueda()`,
`buscando`). El atajo lo pone el studio con su acción. `aVentana(pagina, x, y)` da un punto de la página en la ventana.

### ListaErrores (3.1)

Errores y avisos como errores presentables, en lista (de LaTeX Studio): `modelo` con los roles `nivel` (`error` ·
`aviso` · `tipografia` · `informacion`), `titulo`, `mensaje`, `causa`, `accion`, `detalle`, `ubicacion`, `linea` (los
que falten, vacíos); cada fila con su título, «archivo:línea», «Causa probable», «Qué hacer», el mensaje original y el
detalle técnico desplegable; `cabecera` (lo que el studio ponga arriba: sus filtros), `actual`, `mensajeVacio` ·
`explicacionVacia` · `iconoVacio`, `nombreAccesible`; señal `elegido(indice)` (clic o Intro: ir a la línea). Hermana de
`ListaDiagnosticos` (2.3), que solo tiene mensaje, archivo y línea.

### PasosEscritura · LineaPasos (3.1)

`PasosEscritura`: la barra de los seis pasos de una escritura (Plan · Afectados · Conflictos · Ejecutar · Verificar ·
Informe; Filesystem y Lliphi la tenían igual): `pasos` (los seis por omisión), `alcanzado` (1…6, el último hecho),
`actual` (0…5, el que se muestra), `cuentas` (`gui_comun.pasos.cuentas`), `bloqueado` (un conflicto que bloquea marca
«Ejecutar»); señal `elegido(paso)`; en poco ancho cada paso se encoge y su texto se corta. `LineaPasos`: los pasos de
un proceso que ocurre fuera, como línea de tiempo vertical (la puerta de escritura de Biblioteca, de donde viene; las
fases de Huella): `pasos` (`[{titulo, explicacion, estado, detalle}]`, estado ∈ `gui_comun.pasos.ESTADOS`), `titulo`,
`resumen`, `elegible` y `actual`; señal `elegido(indice)`.

### GraficoXY · PaletaCategorica (3.1)

`GraficoXY` (de Simuladores Studio) dibuja con Canvas: `datos` (`{lineas: [{nombre, rol, x, y}], barras:
{categorias, valores, roles}, puntos, equilibrio, verticales, horizontales, limites, etiquetaX, etiquetaY, anotacion}`:
cada línea con su propio x, sin remuestrear como `Grafico`), `base` (otro igual, punteado y atenuado debajo),
`limites`, `marcaX`, `invalido` · `nivelInvalido` · `motivoInvalido` (la marca de un resultado que no se presenta como
bueno), `nombreDatos` · `nombreBase`, `mensajeVacio`, `nombreAccesible`; el valor bajo el cursor y la leyenda.
`PaletaCategorica` (un `QtObject`): `rol(nombre)` pinta un rol con significado (`azul`, `rojo`, `verde`, `dorado`,
`morado`, `cian`, `gris`, `texto`; de `gui_comun.paleta.rol`) con los colores semánticos del tema (azul, morado y cian
derivados si el tema no los trae), e `indice(i)` da categorías sin significado (el acento girado en séptimos).

### EtiquetaNivel (3.1)

4.7: el icono toma el color del nivel también con temas de iconos que no recolorean (`IconoTenido`).

Una etiqueta redondeada con el color semántico de `nivel` (`positivo`, `neutro`, `negativo`, `activo`, `inactivo`) y un
`icono` opcional: «instalado», «conflicto», «local».

### TerminalSalida (4.1)

La salida de una orden como una terminal (de la `TerminalSimulacion` de Dotfiles): `lineas` (textos o `{texto,
nivel}`), `orden` (arriba, en monoespaciada, con su ayuda emergente si no cabe), `titulo`, `icono`, `accion` (una
`Accion`: un botón con texto a la derecha), `mensajeVacio` · `explicacionVacia`, `nombreAccesible`, `seguirAlFinal`
(cada línea nueva lleva al final), `ajustarLineas` (falso: sin partir, con desplazamiento horizontal). El nivel de una
línea es el suyo o el de la primera de `reglas` (`[{contiene, nivel}]`) que aparezca en ella; si ninguna,
`nivelPorOmision` (""). Por omisión `reglas` = `reglasComunes` («[ERROR», «✗» → negativo; «[WARN», «Saltado» → neutro;
«✓», «[SUCCESS», «[OK]» → positivo); se amplían delante: `reglas: [{contiene: "Archivo real existe", nivel:
"negativo"}].concat(reglasComunes)`. `nivelDe(linea)`, `colorDe(nivel)`, `cuantas`, `vista` (la `ListView`).

### Piezas del acabado (4.2): BarraFlotante · GrupoOpciones · OpcionColor · SelectorSegmentado · BotonCierre · BotonPrincipal

4.7: una opción sin texto se anuncia por su `descripcion`; `SelectorSegmentado.soloIconos`; `OpcionColor` no
enmascara un icono que no es simbólico y lo dice una vez por stderr (`iconoSimbolico`). `BotonCierre` con `text` ya
no pinta el texto bajo la X (el texto es su nombre accesible y su ayuda). `BotonPrincipal` usa el color del texto
cuando el acento se confunde con el negativo (`neutro`).

El lenguaje visual común desde la barra de la selección de Ñawinchay (`nawinchay/docs/figuras/nawinchay-barra-anotar*.png`):
opciones reconocibles como botones, con estado al pasar, al elegir y con el foco; grupos en contenedores, no solo
separados por rayas; superficies flotantes con sombra del tema; lo elegido teñido del acento, nunca en bloque lleno.

| pieza | qué es | propiedades y señales |
|---|---|---|
| `BarraFlotante` | `Pane` que flota sobre el contenido: fondo de la vista, `cornerRadius × 2`, borde tenue y sombra (más honda en oscuro) | `contentItem`; `elevada` (sin sombra: false); `oscuro` |
| `GrupoOpciones` | el «pozo»: píldora apenas más oscura (o clara) que su fondo, con las opciones en fila | hijos; `titulo` (lectores de pantalla) |
| `OpcionColor` | opción en píldora: punto de color (un dato; sin él, el acento), tinte al pasar, rellena y con borde si es la elegida, borde doble con el foco | `text`, `icon.name`, `color`, `elegida`, `atajo`, `descripcion`, `compacta`, `iconoMonocromo`; `clicked` |
| `SelectorSegmentado` | una entre pocas opciones en un `GrupoOpciones`; ← → con el teclado. No se asigna `actual`: quien lo usa lo enlaza a su estado y lo cambia en `onElegida` | `opciones: [{clave, texto, icono?, contador?, color?, atajo?, descripcion?, visible?}]`, `actual`, `compacto`; `elegida(clave)` |
| `BotonCierre` | la X monocroma (`close-symbolic`, o `window-close-symbolic` de Breeze) que se aviva al pasar | `text` (lo que hace: ayuda y nombre accesible); `clicked` |
| `BotonPrincipal` | la acción principal: relleno del acento y texto de contraste; anillo con el foco | `text`, `icon.name` o `accion` (una `Accion`) |
| `FondoSeleccion` | el fondo de una fila de lista propia: tinte del acento y marca a la izquierda si es la elegida, velo al pasar, borde con el foco | `elegida`, `sobre`, `pulsada`, `foco`, `conMarca`, `redondeada` |

Reglas del acabado: los colores salen de `Kirigami.Theme` mezclados con `Kirigami.ColorUtils` (`tintWithAlpha`,
`linearInterpolation`); el color de una opción es un dato del modelo; lo elegido es un tinte de `highlightColor` al
0,22–0,30 con su marca o su borde; el foco por teclado se ve; ningún icono de cierre rojo.

### FondoVentana (4.3)

El fondo de una superficie del marco que está directamente sobre la ventana (un panel lateral, una barra): con la
ventana translúcida no pinta nada (dos capas con alfa se suman: el panel quedaría más opaco que el marco), y con la
ventana opaca, `Kirigami.Theme.backgroundColor` de su conjunto de colores, como antes. Lo usan `PanelNavegacion`,
`PanelDetalles`, la barra de menú y las barras de herramientas de `VentanaBase`; un studio lo pone en sus paneles del
marco (`background: FondoVentana {}`), nunca en una zona de lectura.

| propiedad | tipo | qué es |
|---|---|---|
| `separador` | `string` | `"arriba"`, `"abajo"` o `""`: la raya de una barra de herramientas |
| `translucida` | `bool` (solo lectura) | si la ventana es translúcida ahora |

### EstiloSeleccion (4.4, singleton)

4.7: `acento(tono)` y `sobreAcento(tono, sobre, fondo)`: el tono del tinte y de la marca, que pasa al color del texto
cuando el acento se confunde con el negativo (`seConfunden(a, b)`, `distanciaTono(a, b)`; `negativo` y `neutro` los
pone `VentanaBase`, y `VentanaBase.acentoSeguro: false` lo apaga). El bloque lleno «como Dolphin» no cambia.

Cómo se marca lo elegido: con el esquema predeterminado, el tinte del acento con su marca (4.2); con «como Dolphin»
(`aplicacionStudio.esquemas.seleccionLlena`), un bloque lleno como el de Dolphin, sin marca y con el texto resaltado.
`llena`, `conMarca`, `alfa`; `fondo(base, acento, tinte)`, `texto(normal, resaltado)`. Para las filas propias de un
studio, mejor `FondoSeleccion`, que ya lo usa.

### MenuGlobalAcciones (4.4)

Un menú del registro de acciones en el menú global de Plasma (`Qt.labs.platform`), misma entrada que `MenuAcciones`;
lo usa `VentanaBase` cuando hay menú global. Se llena solo después de unirlo a su barra o menú (`unido`).

### Diseno (4.6, singleton de `GuiComun.Diseno`)

Las medidas con nombre de la familia (`import GuiComun.Diseno`); todo derivado de `Kirigami.Theme` y `Kirigami.Units`.
Espacio: `fino`, `ajustado`, `separacion`, `holgado`, `seccion`, `margenPagina`, `anchoLectura`, `anchoFormulario`,
`anchoPanel`. Forma: `radio`, `trazo`, `trazoGrueso`. Filas: `altoFila(densidad)`, `objetivoMinimo`. Movimiento:
`breve`, `medio`, `largo`, `curva`. Capas: `capa(alfa)`, `alfaSobre`, `alfaPulsado`, `alfaPozo`, `alfaBorde`, `borde`.
Letra: `puntosCifra`, `puntosTitular`. Niveles: `colorNivel(nivel)`, `fondoNivel(nivel)`,
`nivelDeMedida(fraccion, aviso, critico)`, `oscuro`. El criterio está en `sistema-de-diseno.md`.

4.7: `textoTenue` (el texto al 72 %, `alfaTenue`: contraste de 4,5:1 o más en claro y en oscuro; para un texto
secundario que hay que poder leer, donde `disabledTextColor` no llega), `contraste(a, b, fondo)`,
`distanciaTono(a, b)`. `acento` y `sobreAcento`: el acento del tema o, si se confunde con el color negativo, el del
texto (`acentoConfuso`; `evitarConfusion: false` lo apaga); `colorNivel("activo")` y `fondoNivel("activo")` lo usan.

### Indicador · TiraIndicadores · TrazoTendencia (4.6)

Las cifras de una página sin tarjetas. `Indicador`: `valor`, `rotulo`, `detalle`, `nivel` (el color del detalle),
`tendencia` (lista de números), `icono`, `interactiva`, `ayuda`; señal `pulsada()`. `TiraIndicadores`: `indicadores`
(`[{clave, valor, rotulo, detalle?, nivel?, tendencia?, icono?, interactiva?, ayuda?}]`), `anchoMinimo`; señal
`pulsado(clave)`; baja de renglón cuando no caben. `TrazoTendencia`: `valores`, `nivel`, `relleno`, `descripcion`.

4.7: `Indicador.alternable` y `elegida` (un filtro que se queda puesto: fondo de `FondoSeleccion`,
`Accessible.checked`), `detalleCorto` y `estrecha` (con poco ancho el detalle pasa al corto o se elide); su icono se
tiñe con `IconoTenido`. `TiraIndicadores` ya no pide alto (`Layout.fillHeight: false`), reparte columnas iguales y
acepta `detalleCorto`, `prioridad`, `elegida` y `alternable` por indicador; `alEstrechar`: `"renglones"` (baja de
renglón) o `"prioridad"` (deja las de mayor prioridad; `visibles`, `ocultas`).

### BarraMedida · AnilloProgreso (4.6)

Cuánto de un todo. Ambos: `valor` (0 a 1), `nivel` (fijo) o `aviso` y `critico` (umbrales: cambia solo a «neutro» y a
«negativo»), `texto`; de lectura, `fraccion` y `nivelEfectivo`. `BarraMedida` además `descripcion`; `AnilloProgreso`,
`rotulo`, `grosor`, `lado`, `textoCentro`. No son el progreso de una tarea (eso es la barra de estado).

4.7: `marca` (0 a 1) dibuja un umbral en ambos y se dice en el nombre accesible. `BarraMedida.color` (el de una
categoría) gana al nivel; `anchoTexto` reserva el ancho del texto para que las barras de una lista acaben en la misma
columna; las cifras son de ancho fijo (`tnum`).

### IconoTenido (4.7)

`IconoTenido { source; color }`: un icono del tema en el color pedido aunque el tema no lo recoloree. Si el icono es
de un solo color se tiñe por su alfa (`image://gui-comun-icono/<nombre>?<color>`, de `gui_comun.iconos`); si tiene
varios, se deja como es (`propio`). Lo usan `EtiquetaNivel`, `Indicador` y `PanelNavegacion`.

### EtiquetaRuta · MenuDeRuta (4.7)

`EtiquetaRuta { ruta; prefijo }`: una ruta en una línea, con la carpeta de inicio como «~» (`corta`), cortada por el
principio si no cabe y entera en la ayuda y en el nombre accesible. `MenuDeRuta { ruta; carpeta; escritorio }`: abrir
con su aplicación (o la carpeta), mostrar en el gestor de archivos y copiar la ruta; `abrirEn(ruta, carpeta)`,
`abrir()`, `mostrar()`, `copiar()`, señal `copiada(ruta)`; las órdenes que se declaren dentro van al final. No se
llama `MenuRuta`: así se llaman las copias de Pichay y Filesystem, con otras propiedades.

### EtiquetaCampo · DatoCampo (4.7)

Fichas de solo lectura. `EtiquetaCampo`: el nombre de un dato, tenue y alineado arriba, para la primera columna de un
`GridLayout`. `DatoCampo { rotulo; valor; vacio; anchoRotulo }`: el par completo, con el rótulo de ancho fijo; los
hijos van bajo el valor. `PaginaFormulario` es para lo que se edita.

### Pista con acción (4.6)

`Mensajes.mostrarPista(texto, accion)` con `accion = {texto, icono?, ejecutar}`: `BarraEstado` muestra el botón al lado
de la pista durante `duracionPistaConAccion` (12 s). `accionPista`, `ejecutarAccionPista()`.

![La página de indicadores y medidas](figuras/galeria-indicadores-claro.png)

### MenuAcciones · BotonAccion

4.7: `Acciones.en_menus()` (los nombres que están en algún menú), `sin_menu()` y `enMenu(nombre)` desde QML;
`marcar(nombre, valor)` es un `Slot`.
4.5: los submenús se construyen al abrirse; sus atajos funcionan desde el arranque.

4.2: `BotonAccion` marcable se ve con un tinte del acento y su borde (con su propio icono y texto); `plano: false`, con borde fuera de una barra.

`MenuAcciones { acciones; elementos; titulo; conAtajos }`: un `Menu` construido desde `[{tipo: "accion", nombre} |
{tipo: "separador"} | {tipo: "menu", titulo, elementos}]` (lo que produce `Acciones.definir_menus`); con
`conAtajos: false` para los contextuales. `BotonAccion { accion; conTexto }`: un `ToolButton` ligado a una `Accion`.

## 2. Python

| módulo | API |
|---|---|
| `nucleo.Aplicacion(app_id, nombre, version=, organizacion=, idioma="es", nombre_ajustes=)` | 3.0: una `QApplication` (el diálogo de archivos de KDE). `.exponer(nombre, objeto)` (también `studio.<nombre>`), `.cargar(qml)`, `.ejecutar(qml, humo=False)` (4.7: al salir espera los hilos de las tareas, `espera_al_salir_ms`), `.ventana()`, `.capturar(png, espera_ms, salir=, cuando=, plazo_ms=, repintar=, asentar_ms=, al_capturar=)` (4.7: `cuando` es una condición que se espera hasta `plazo_ms`; aparta el puntero y repinta la escena antes de la foto), 4.7: `.repintar()`, `.apartar_puntero()`, `.sin_pantalla()`, `.iconos`, `.cerrar()`, `.traducciones`, `.mensaje_de_fallo()`; 3.0: `.errores`, `.escritorio` (expuestos con esos nombres), `.error(descripcion, causa, recurso, accion, detalle, nivel)`; `aplicacionStudio` en QML (appId, nombre, version, binding, versionGuiComun, versionQt; 3.0: errores, escritorio) |
| `esquemas` (4.4) | `opciones(nombres_app, entorno=)` → [{id, nombre}] (`""` predeterminado, `"kvantum"` como Dolphin, los instalados); `esquema_kvantum(nombres_app, entorno=, destino=)` → la ruta del `.colors` generado (en `$XDG_CACHE_HOME/gui-comun/esquemas/`) o None; `ruta_de(eleccion, …)`, `esquemas_instalados()`, `esquema_del_sistema()`, `paleta_de(ruta)`; `Esquemas(app, nombres_app, organizacion)`, expuesto como `aplicacionStudio.esquemas`: `actual`, `opciones`, `seleccionLlena`, `alfaSeleccion`, `ruta`, `elegir(id)` (guarda `ventana/esquema` y aplica al momento), `registrar_acciones(acciones)`; `predeterminado()` |
| `translucidez` (4.3) | `decidir(nombres_app, preferida=, entorno=)` → `Decision(posible, activa, opacidad, motivo, tema)` (Python puro: `widgetStyle` de la cascada de `kdeglobals` o `QT_STYLE_OVERRIDE`, el tema de `kvantum.kvconfig` con `[Applications]` y la variante `…Dark` de `kvantum-dark`, `translucent_windows`, `blurring`, `reduce_window_opacity`, `opaque=`; opaca sin pantalla o con `GUI_COMUN_TRANSLUCIDA=0`); `preparar_superficie(app_creada)` (canal alfa); `DesenfoqueKWin(cargar=)`: `disponible()` (`KWindowEffects::isEffectAvailable(BlurBehind)`), `aplicar(ventana, activo)` (`enableBlurBehind` por ctypes, región vacía = toda la ventana; sin efecto no llama a nada); `Translucidez(decision, organizacion, desenfoque=, preferida=)`, expuesto como `aplicacionStudio.translucidez`: `activa`, `posible`, `opacidad`, `motivo`, `preferida`, `preferir(bool)`; `leer_preferencia`/`guardar_preferencia` (`ventana/translucida` en `<organización>/gui-comun.conf`); sueltas `leer_ini`, `estilo_de_programas`, `tema_kvantum`, `ruta_tema`, `leer_tema` |
| `notificaciones.Notificador(app_id, nombre, icono=)` (4.1) | expuesto como `notificador`: `disponible`, `notificar(texto, tipo)` → `bool` (por `notify-send`; información y éxito transitorios, cada uno reemplaza al anterior); `notificarConAcciones(texto, tipo, [{clave, texto}])` → id (0 sin escritorio), señales `accionElegida(id, clave)` y `notificacionCerrada(id)`, `enviado(texto, tipo)`; suelta `orden(texto, tipo, nombre, app_id, icono=, reemplazar=, acciones=)` |
| `escritorio.Escritorio(errores, lanzar=, abrir_url=, buscar=)` (3.0) | `abrirConAplicacion(ruta)` (también una dirección web), `mostrarEnDolphin(ruta)`, `abrirCarpeta(ruta)` → `bool` (falso y error presentado si no existe o no arranca); `rutaDeUrl(url)`, `urlDeRuta(ruta)`, `existe(ruta)`, `hayDolphin`; `ruta_local(texto)`; 4.7: `rutaCorta(ruta)`, `copiarTexto(texto)` |
| `errores.Errores(consola)` (3.0) | `.presentar(descripcion, causa=, recurso=, accion=, detalle=, nivel=)` → dict (4.7: con `recursoTexto`, el recurso con «~»; la orden de `desde_proceso`, también); `presentarTexto(5 textos)` y `presentarMapa({...})` desde QML; `.desde_excepcion(exc, descripcion, recurso=, accion=)`; `.desde_proceso(descripcion, argv, codigo, salida)`; la cola: `actual`, `cuantos`, `omitidos` (más de 20 seguidos), `descartar()`, `limpiar()`, `pendientes()`; señales `presentado(mapa)`, `cambiado`. `explicar(exc)` y `explicar_codigo(codigo, salida)` → (causa, acción); `predeterminado()` (el de la aplicación) |
| `acciones.Acciones` | `.registrar(nombre, texto, icono, atajo, grupo, habilitada=, marcable=, marcada=, descripcion=, al_disparar=, operacion=, consecuencias=, confirmar=)` → `Accion` (3.0: `operacion` ∈ `OPERACIONES`; instalación, publicación y eliminación exigen `consecuencias` y siempre confirman); `.estandar(nombre_app, paneles=True, atajos=None)`; 3.0: `.fijar_atajo(nombre, atajo)`, `.conflictos()`, `.peticion(nombre)`, `.confirmar(nombre)`, señal `confirmacionPedida(mapa)`; `.definir_menus([...])`; `.definir_barra([...])`; `.anadir_fuente(fn)`; `.accion(nombre)`, `.existe`, `.ejecutar`, `.habilitar`, `.marcar`, `.buscar(texto)`; 4.7: `.en_menus()`, `.sin_menu()`, `.enMenu(nombre)`; señal `disparada(nombre, marcada)`; es modelo de lista |
| `acciones.Accion` | propiedades `nombre`, `texto`, `textoPlano`, `icono`, `atajo`, `atajoTexto`, `grupo`, `habilitada`, `marcable`, `marcada`, `visible`, `descripcion`; 3.0: `operacion`, `operacionTexto`, `requiereConfirmacion`, `consecuencias`; `.conectar(fn)`, `.disparar()` (si confirma, solo pide), `.confirmar()`, `.fijar_atajo(a)`; señales `disparada(marcada)`, `confirmacionPedida`, `atajoCambiado` |
| `tareas.Tareas(consola, errores=)` | 3.0 en `.funcion` y `.proceso`: `operacion=`, `verificar=` (`f(valor)` → `bool` o `(bool, texto)`, tras el éxito), `error=` (`False` o un dict que redacta); al fallar presenta un error; propiedades `operacion`, `operacionTexto`; señales `verificada(nombre, ok, detalle)`, `resultado(mapa)`; cancelar termina en `("warn", "cancelada")`. `.funcion(nombre, fn, *args, al_terminar=, al_fallar=, **kw)`, `.proceso(nombre, argv, cwd=, al_terminar=, progreso_de=, entrada=, entorno=)` (el proceso en su propio grupo; 2.3: `progreso_de(texto)` → `(porcentaje, elemento)` o `None` por cada línea de la salida; 2.5: `entrada`, el texto que se escribe en su entrada estándar y se cierra, sin ella cerrada; `entorno`, variables añadidas), `.cancelar()` (a la función, su `cancel_cb`; al proceso, `SIGTERM` al grupo entero); `activa`, `nombre`, `progreso`, `elemento`, `cuantas`; señales `iniciada`, `cambiada`, `linea`, `terminada(nivel, nombre, detalle)`. 4.7: `.esperar(ms, cancelar=False)` → `bool`, espera hasta que no quede ningún hilo corriendo (también los que nacen mientras espera); `.vivos()`; suelta `esperar_todas(ms, cancelar=)`; la orden de `.proceso` se escribe con la carpeta de inicio como «~» |
| `format` | `format_size`, `format_duration`, `timestamp`, `stamp_for_filename`; 4.7: `ruta_corta(ruta)`, `sin_casa(texto)`, `fecha_corta(cuando)` («lun 8 dic, 05:00»), `hace(cuando)` y `edad_legible(horas)` («hace 3 h», «hace 2 d»), `dentro_de(cuando)` («en 3 h»), `plazo_legible(horas)`, `calendario_legible(on_calendar)`, `instante(cuando)` |
| `iconos` (4.7) | `Iconos` (`aplicacionStudio.iconos`): `existe(nombre)`, `simbolico(nombre)`, `avisar(componente, nombre)`; `ProveedorIconos` (`image://gui-comun-icono/<nombre>?<color>`); sueltas `imagen`, `de_un_color`, `es_simbolico`, `tenir` |
| `consola.Consola` | `.salida`, `.registro` (`ModeloConsola`: `escribir`, `limpiar`, `texto`, `textoConHora`, `lineas`), `.escribir(texto, nivel)`, `.registrar(nivel, texto)`, `.log(nivel, texto)`; señal `escrita` (una por escritura). `textoCambiado` se agrupa: al instante la primera vez y, en una ráfaga, a lo sumo una cada `INTERVALO_MS` (100 ms, o cuatro veces lo que tardó en pintarse el anterior, hasta 2 s), con una última al final; `limpiar` avisa enseguida |
| `modelos.ModeloLista(roles, filas)` | `.poner`, `.anadir`, `.quitar`, `.actualizar`, `.fila(i)`, `.todas()` (3.1: también desde QML), `filas` |
| `modelos.ModeloFiltrado(origen)` | `.ordenar(columna, descendente)`, `.filtrar(texto)`, `.aceptar_con(criterio)`, `.filaOrigen`, `.filaVisible`, `filas`, `columnaOrden`, `descendente` |
| `modelos.ModeloTabla(columnas, filas)` (2.1) | `columnas` = [(título, clave)]; filas de dict con esas claves y, opcionales, `nivel`, `icono` (texto o {clave: icono}), `habilitado`, `crudo` ({clave: valor} para ordenar); `.poner`, `.anadir`, `.quitar`, `.actualizar`, `.fila(i)`, `.todas()`, `.clave(c)`, `filas`, `columnas` |
| `modelos.ModeloArbol(columnas, raices)` (2.1) | nodos de dict: `valores` (uno por columna), `nivel`, `icono` (texto o {columna: icono}), `habilitado`, `hijos` (lista o función `f(nodo)` que se consulta al expandir) y lo propio; `.poner`, `.recargar(indice)`, `.datos(indice)`, `.ruta(indice)`, `.todas(indice)`, `filas`; 3.1: `.ordenar(columna, descendente)` (cada nivel; `grupo` va primero, p. ej. carpetas antes que archivos; `orden`, una lista por columna, da el valor crudo), `columnaOrden`, `descendente` |
| `i18n.instalar(motor, idioma)` | el objeto de contexto con `i18n`, `i18nc`, `i18nd`, `i18ndc`, `i18np`, `i18ncp`, `i18ndp`, `i18ndcp` y las `xi18n*` (gettext sobre `/usr/share/locale`) |
| `qt` | `BINDING`, los nombres de QtCore/QtGui/QtQml con la API de PySide6, `cast`, `rol`, `roles`, `version_qt` |
| `galeria.captura.entorno_de_captura(carpeta, esquema=, sin_pantalla=, graficos=, base=, casa=)` (4.6) | el entorno aislado de un `capturar.py`; 4.7: `casa` (una carpeta de inicio temporal), y `MPLCONFIGDIR` y `TEXMFVAR` se quedan en las cachés del usuario (`casa_del_usuario()`, `cache_del_usuario()`, `texmfvar_del_usuario()`) |
| `galeria.esquema.entorno_con_esquema(colors)` | el entorno de un proceso con otro esquema de color de KDE (kdeglobals temporal); 3.1: y el tema de Kvantum del mismo nombre si existe (con `QApplication` los controles los pinta Kvantum); 4.1: con Kvantum, `widgetStyle` = `kvantum-dark` o `kvantum` según el esquema (`kvantum_a_juego(colors, config)`, `es_oscuro(colors)`) |
| `galeria.vivo` (4.1) | la prueba del cambio de esquema en vivo, aislada: `correr_en_bus_propio(orden, env, carpeta)` (bajo `dbus-run-session`, entorno marcado con `MARCA`; al acabar detiene los servicios huérfanos del bus, como `xdg-desktop-portal-kde` y `ksecretd`, por PID y solo los de esa marca); `huerfanos(carpeta)`, `detener_huerfanos(carpeta, simular=)`; dentro del hijo, `en_bus_propio()` y `aplicar_esquema_en_vivo(colors)` (kdeglobals temporal, Kvantum a juego y `notifyChange` solo en el bus propio; falso en el de la sesión o sobre `config_real()`, la de la cuenta del usuario aunque `$HOME` sea una casa falsa) |
| `diferencias` (3.1) | `analizar(texto_diff)` y `comparar(antes, despues, ruta=, izquierda=, derecha=)` → `{cabecera, trozos, filas, anadidas, quitadas, binario, vacia, recortado}` para `VistaComparacion`; `parche_de_trozo(d, i)` y `parche_de_lineas(d, filas, inverso=False)` para `git apply --cached [--recount] [-R]` |
| `editor.ControladorEditor(consola=None, definiciones=, definicion=)` (3.1) | el de `EditorTexto`: `abiertos` (modelo: ruta, nombre, carpeta, modificado, definicion, solo_lectura), `abrir`, `cerrar`, `cerrarTodos`, `fijarActual`, `actual`, `indiceActual`, `leer`, `guardar(ruta, texto, forzar)`, `guardarComo`, `aceptarDisco`, `cambioEnDisco`, `marcarModificado`, `hayModificados`, `modificados`, `buscar`, `reemplazar`, `definicionDe`, `soltar()` (al cerrar); señales `cambioExterno(ruta)`, `guardadoArchivo`, `aviso`. Sueltas: `definicion_de(ruta, mapa)`, `buscar`, `reemplazos`, `DEFINICIONES`, `COMENTARIOS` |
| `edicion` · `acciones_edicion` (4.5) | operaciones puras `(texto, inicio, fin, argumento) → (texto, inicio, fin) \| None` · `registrar_edicion(acciones, emitir, atajos=, proyecto=)` → `MenuEdicion(elementos, nombres)` con `.habilitar(acciones, si)`; `ordenes(acciones, emitir, filas, grupo)`; `nombres_de(elementos)`. En `ControladorEditor`: `registrarOperaciones(ops, definicion="")` y `fijarProsa(funcion)` |
| `busqueda.BusquedaArchivos(archivos)` · `comprobacion.Comprobacion(comprobar, consola)` (4.5) | `buscar(texto, …, abiertos)`, `rutas` · `revisar(ruta, texto)`, `modelo`, `lineas`, `total`, `errores`, `vecina(linea, paso)`, `lineaDe(indice)` |
| `simbolos.Simbolos()` · `fragmentos.Fragmentos(de_fabrica)` · `estadistica` (4.5) | los símbolos de `PanelSimbolos` · los fragmentos de fábrica y los propios (`lista`, `expandir`) · las cuentas de `DialogoAnalisis` |
| `visor_pdf.VisorPdf(cache, variable_motor=)` (3.1) | el de `VistaPdf`: `abrir(pdf)`, `recargar()`, `cerrar()`, `paginas` (modelo), `motor` (`qtpdf` · `pdftoppm`), `pdf`, `pdfUrl`, `revision`, `total`, `anchoMaximo`, `zoom`, `ajustarAncho`, `escala`, `acercar`, `alejar`, `ajustarA(ancho)`, `pedir`, `pedirMiniatura`, `marcarRecuadro(pagina, x, y, ancho, alto)`, 3.2: `abrirEnlace(url)` (solo http, https, mailto), `apagar()`; señales `irAPagina`, `marcar`, `aviso`. Sueltas: `paginas(pdf)`, `renderizar(pdf, pagina, ppp, cache)`, `podar(cache, limite, conservar)`, `hay_qtpdf()` |
| `miniaturas.ProveedorMiniaturas(carpeta, anchos=, tope_mb=, claves_son_rutas=)` (3.1) | un `QQuickImageProvider` asíncrono para `image://<nombre>/<clave>[/<tamaño>]` (con `claves_son_rutas`, `image://<nombre>/<ruta>[@<tamaño>]`): lee el origen en solo lectura escalado al leer y cachea en JPEG con poda por tope; `.fijar_rutas({clave: ruta})`; sueltas `miniatura(origen, carpeta, clave, ancho)` y `podar(carpeta, tope)` (de las portadas de Biblioteca) |
| `pasos` (3.1) | `Plan(tipo, titulo, carpeta, descripcion, afectados, conflictos, interno)` con `bloqueado` y `como_dict()`; `cuentas(plan, resultado, verificado)`, `verificacion(filas)`, `informe(plan, resultado, verificado, herramienta=, pasos=)` (Markdown; 4.1: `pasos`, los nombres del studio, titulan las secciones; sin ellos, `TITULOS_INFORME`), `nombre_informe(plan)`; para `LineaPasos`: `linea([(clave, titulo, explicacion)])`, `fijar(pasos, clave, estado, detalle)`, `ESTADOS`, `NIVEL` |
| `paleta` (3.1) | `rol(color, orden)` y `roles(colores)`: un color de matplotlib (hex, nombre, `C0`, `tab:*`) → `azul` · `rojo` · `verde` · `dorado` · `morado` · `cian` · `gris` · `texto` |
| `qt` (3.1) | además, `QImage`, `QImageReader`, `QQuickImageProvider`, `QQmlImageProviderBase` |

## 3. Lo que falta (3.x)

- `org.kde.kirigamiaddons.settings` cuando Kubuntu lo empaquete (hoy `DialogoAjustes` reproduce su anatomía).
- (Hecho en 3.1: el orden por cabecera de `ArbolDatos`, en el propio `ModeloArbol`, sin `org.kde.kitemmodels`.)
- La vista previa con QtWebEngine de Quarto (`VistaWeb`) y la de imágenes, audio y vídeo de Raphi (`VistaPrevia`,
  `ReproductorMedios`): candidatas para cuando un segundo studio las pida.
