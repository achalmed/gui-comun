// Galeria.qml — la galería de GuiComun: la VentanaStudio real con cada componente en una página, datos de muestra.
import QtQuick
import QtQuick.Layouts
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami
import org.kde.kirigamiaddons.formcard as FormCard
import GuiComun
import GuiComun.Diseno

VentanaStudio {
    id: ventana
    title: "Galería de GuiComun"
    acciones: studio.acciones
    tareas: studio.tareas
    consola: studio.consola
    descripcion: "La galería de componentes del marco común de la familia de studios: cada componente con datos de muestra, en claro y oscuro según el esquema del escritorio."
    autor: "Edison Achalma"
    sitio: "https://github.com/achalmed/gui-comun"
    resumen: repos.filas + " repositorios · 6 sincronizados · 2 con cambios · 1 por traer · 1 desactivado"
    contexto: tabla.filaActual >= 0 ? repos.data(repos.index(tabla.filaActual, 0)) + " · " + repos.data(repos.index(tabla.filaActual, 1)) : ""
    mostrarInferior: true

    readonly property var paginas: [
        { nombre: "espacio", texto: "Espacio de trabajo", icono: "window" },
        { nombre: "tabla", texto: "TablaDatos", icono: "view-list-details" },
        { nombre: "arbol", texto: "ArbolDatos", icono: "view-list-tree" },
        { nombre: "navegacion", texto: "PanelNavegacion", icono: "view-sidetree" },
        { nombre: "detalles", texto: "PanelDetalles", icono: "view-right-new" },
        { nombre: "inferior", texto: "PanelInferior", icono: "utilities-terminal" },
        { nombre: "mensajes", texto: "Mensajes", icono: "dialog-information" },
        { nombre: "acciones", texto: "Acciones y menús", icono: "configure-shortcuts" },
        { nombre: "formulario", texto: "Formularios (Addons)", icono: "document-edit" },
        { nombre: "texto", texto: "VistaTexto", icono: "text-x-generic" },
        { nombre: "diagnosticos", texto: "ListaDiagnosticos", icono: "data-warning" },
        { nombre: "grafico", texto: "Grafico", icono: "office-chart-line" },
        { nombre: "formulario_ficha", texto: "PaginaFormulario", icono: "document-properties" },
        { nombre: "ventana_base", texto: "VentanaBase (3.0)", icono: "window-new" },
        { nombre: "escritorio", texto: "Escritorio y diálogos (3.0)", icono: "system-file-manager" },
        { nombre: "errores", texto: "Errores presentables (3.0)", icono: "dialog-error" },
        { nombre: "operaciones", texto: "Operaciones (3.0)", icono: "dialog-question" },
        { nombre: "diferencias", texto: "VistaComparacion (3.1)", icono: "document-compare" },
        { nombre: "editor", texto: "EditorTexto (3.1)", icono: "document-edit" },
        { nombre: "pdf", texto: "VistaPdf (3.1)", icono: "application-pdf" },
        { nombre: "problemas", texto: "ListaErrores (3.1)", icono: "data-error" },
        { nombre: "pasos", texto: "Pasos y estados (3.1)", icono: "run-build" },
        { nombre: "cientifico", texto: "GraficoXY (3.1)", icono: "office-chart-line" },
        { nombre: "opciones", texto: "Opciones y barra flotante (4.2)", icono: "tag" },
        { nombre: "indicadores", texto: "Indicadores y medidas (4.6)", icono: "office-chart-bar" },
        { nombre: "tema", texto: "Tema y unidades", icono: "preferences-desktop-color" }
    ]
    property string paginaActual: paginaInicial || "espacio"
    Component.onCompleted: if (abrirVentanaLibre) Qt.callLater(() => { const v = cVentanaLibre.createObject(null); v.show(); v.requestActivate() })
    readonly property int indicePagina: paginas.findIndex(p => p.nombre === paginaActual)

    Connections {
        target: studio.acciones
        function onDisparada(nombre, marcada) {
            if (nombre === "mensajes.aviso") ventana.mensajes.mostrar("yachay: la rama ha divergido de origin; hay que traer y enviar.", "aviso", [{ texto: "Resolver…", icono: "dialog-warning" }])
            else if (nombre === "mensajes.error") ventana.mensajes.mostrar("No se pudo contactar con github.com (¿sin conexión?).", "error")
            else if (nombre === "editar.buscar") filtro.forceActiveFocus()
            else if (nombre === "editar.todo") tabla.seleccionarTodo()
            else if (nombre === "ver.rama") tabla.mostrarColumna(1, marcada)
            else if (nombre === "ver.ultimo") tabla.mostrarColumna(6, marcada)
        }
    }

    herramientasExtra: [
        Kirigami.SearchField {
            id: filtro
            Layout.preferredWidth: Kirigami.Units.gridUnit * 14
            placeholderText: "Filtrar (Ctrl+F)"
            onTextChanged: repos.filtrar(text)
        }
    ]

    dialogoAjustes: DialogoAjustes {
        title: "Configurar la galería"
        modulos: [
            { titulo: "General", icono: "configure", pagina: paginaGeneral },
            { titulo: "Apariencia", icono: "preferences-desktop-theme", pagina: paginaApariencia }
        ]
    }
    Component {
        id: paginaGeneral
        ColumnLayout {
            FormCard.FormHeader { title: "Repositorios" }
            FormCard.FormCard {
                FormCard.FormTextFieldDelegate { label: "Directorio base"; text: "~/Documentos" }
                FormCard.FormCheckDelegate { text: "Traer antes de analizar (git fetch)"; checked: true }
                FormCard.FormSpinBoxDelegate { label: "Días de actividad reciente"; from: 1; to: 90; value: 7 }
            }
        }
    }
    Component {
        id: paginaApariencia
        ColumnLayout {
            FormCard.FormHeader { title: "Tabla" }
            FormCard.FormCard {
                FormCard.FormCheckDelegate { text: "Filas alternas"; checked: true }
                FormCard.FormComboBoxDelegate { text: "Agrupar por"; model: ["Nada", "Grupo", "Estado"]; currentIndex: 1 }
            }
        }
    }

    navegacion: PanelNavegacion {
        actual: ventana.paginaActual
        secciones: [
            { titulo: "Galería", filas: ventana.paginas.map(p => ({ nombre: p.nombre, texto: p.texto, icono: p.icono })) },
            { titulo: "Estado (muestra)", filas: [
                { nombre: "f.todos", texto: "Todos", icono: "folder-git", contador: 10 },
                { nombre: "f.cambios", texto: "Con cambios", icono: "document-edit", contador: 2 },
                { nombre: "f.enviar", texto: "Sin enviar", icono: "upload-media", contador: 2 },
                { nombre: "f.traer", texto: "Por traer", icono: "download", contador: 2 } ] }
        ]
        onElegida: nombre => { if (!nombre.startsWith("f.")) ventana.paginaActual = nombre; else actual = nombre }
    }

    centro: StackLayout {
        currentIndex: Math.max(0, ventana.indicePagina)

        // 1. espacio de trabajo: la tabla real
        TablaDatos {
            id: tabla
            modelo: repos
            mensajeVacio: "Ningún repositorio coincide con el filtro"
            columnas: [
                { ancho: 0, minimo: 12, conIcono: true },
                { ancho: 9, secundaria: true },
                { ancho: 12, semantica: true, conIcono: true },
                { ancho: 8 },
                { ancho: 2.5, alinear: "centro", mono: true },
                { ancho: 2.5, alinear: "centro", mono: true },
                { ancho: 0, minimo: 10, secundaria: true, estrecho: true },
                { ancho: 6, secundaria: true, estrecho: true }
            ]
            onOrdenar: (columna, descendente) => repos.ordenar(columna, descendente)
            onActivada: fila => ventana.mostrarDetalles = true
            menuContextual: MenuAcciones {
                acciones: acciones
                conAtajos: false
                elementos: [{ tipo: "accion", nombre: "repo.obtener" }, { tipo: "accion", nombre: "repo.enviar" }, { tipo: "accion", nombre: "repo.sincronizar" }, { tipo: "separador" }, { tipo: "accion", nombre: "repo.confirmar" }]
            }
        }

        // 2. TablaDatos: la misma, explicada
        Pagina {
            titulo: "TablaDatos"
            texto: "TableView + HorizontalHeaderView sobre un QAbstractTableModel (o un ModeloFiltrado). Clic en la cabecera ordena; arrastre entre cabeceras redimensiona; columnas opcionales (`visible`) y que se ocultan al estrechar (`estrecho`); filas alternas; selección múltiple con Ctrl y Mayús; menú contextual; doble clic e Intro activan; Supr avisa. Color semántico solo en la columna `semantica` (rol `nivel`)."
            TablaDatos {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 14
                modelo: repos
                columnas: tabla.columnas
                onOrdenar: (columna, descendente) => repos.ordenar(columna, descendente)
            }
        }

        // 3. ArbolDatos
        Pagina {
            titulo: "ArbolDatos"
            texto: "TreeView de Qt Quick con la misma anatomía y roles que TablaDatos (display, nivel, icono, habilitado): flecha de expandir en la primera columna, ← → por teclado, selección por filas, menú contextual, doble clic e Intro; con `ordenable` (3.1), un clic en la cabecera ordena cada nivel. El modelo es un ModeloArbol (nodos de diccionario; los hijos pueden cargarse al expandir: el tercer conjunto) o cualquier QAbstractItemModel; `raiz` acota la vista a un índice."
            ArbolDatos {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 14
                modelo: arbol
                expandirAlCargar: 1
                ordenable: true                          // 3.1: clic en la cabecera
                columnas: [
                    { ancho: 0, minimo: 14, conIcono: true, semantica: true },
                    { ancho: 5, mono: true, alinear: "derecha", secundaria: true },
                    { ancho: 5, alinear: "derecha" },
                    { ancho: 5, alinear: "derecha" },
                    { ancho: 5, alinear: "derecha", estrecho: true }
                ]
                menuContextual: MenuAcciones {
                    acciones: acciones
                    conAtajos: false
                    elementos: [{ tipo: "accion", nombre: "editar.todo" }]
                }
            }
        }

        // 4. PanelNavegacion
        Pagina {
            titulo: "PanelNavegacion"
            texto: "Secciones con Kirigami.ListSectionHeader, filas con icono, texto y contador tenue; plegado, solo iconos con su ayuda emergente (como «Lugares» de Dolphin). Abajo: la misma navegación plegada y sin plegar."
            RowLayout {
                spacing: Kirigami.Units.largeSpacing
                PanelNavegacion { Layout.preferredHeight: Kirigami.Units.gridUnit * 14; secciones: ventana.navegacion.secciones; actual: "f.cambios" }
                PanelNavegacion { Layout.preferredHeight: Kirigami.Units.gridUnit * 14; secciones: ventana.navegacion.secciones; actual: "f.cambios"; plegado: true }
            }
        }

        // 4. PanelDetalles
        Pagina {
            titulo: "PanelDetalles"
            texto: "Cabecera discreta (icono, Heading de nivel 4, botones de icono, ruta en smallFont) y pestañas; cada hijo es una página. Resumen en Kirigami.FormLayout; Cambios con el campo de confirmación al pie."
            PanelDetalles {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 16
                titulo: "git-studio"
                subtitulo: "~/Documentos/git-studio"
                icono: "folder-git"
                accionesCabecera: [acciones.accion("repo.obtener"), acciones.accion("repo.enviar")]
                pestanas: [{ titulo: "Resumen" }, { titulo: "Cambios", contador: cambios.filas }, { titulo: "Historial" }]
                pestanaActual: 1
                Kirigami.FormLayout {
                    QQC2.Label { Kirigami.FormData.label: "Rama:"; text: "wip/2026-11-01-qml" }
                    QQC2.Label { Kirigami.FormData.label: "Estado:"; text: "Cambios sin confirmar"; color: Kirigami.Theme.neutralTextColor }
                    QQC2.Label { Kirigami.FormData.label: "Último commit:"; text: "c9ec7fe · hace 10 min" }
                }
                ListaCambios {}
                ListaHistorial {}
            }
        }

        // 5. PanelInferior
        Pagina {
            titulo: "PanelInferior"
            texto: "Pestañas Salida y Registro sobre gui_comun.consola.Consola; fuente monoespaciada del sistema y resaltado de KSyntaxHighlighting; botones de limpiar y cerrar. En la ventana vive abajo (F4) y se abre solo cuando empieza una tarea."
            PanelInferior { Layout.fillWidth: true; Layout.preferredHeight: Kirigami.Units.gridUnit * 10; consola: studio.consola }
        }

        // 6. Mensajes
        Pagina {
            titulo: "Mensajes"
            texto: "Kirigami.InlineMessage solo para lo que exige atención; se cierran. Un resumen va a la barra de estado, nunca aquí."
            Mensajes {
                id: muestraMensajes
                Layout.fillWidth: true
                Component.onCompleted: {
                    mostrar("Información: el análisis usa la caché de la última vez; F5 lo refresca.", "informacion")
                    mostrar("Sincronización terminada sin errores.", "positivo")
                    mostrar("yachay: la rama ha divergido de origin.", "aviso", [{ texto: "Resolver conflictos…", icono: "dialog-warning" }])
                    mostrar("No se pudo contactar con github.com.", "error")
                }
            }
        }

        // 7. Acciones
        Pagina {
            titulo: "Acciones y menús"
            texto: "Cada operación existe una sola vez en gui_comun.acciones y aparece en el menú, la barra, el menú contextual y la paleta (Ctrl+Alt+I · Ctrl+K) desde el mismo objeto; el atajo se registra una vez. Abajo, el registro entero."
            ListView {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 14
                clip: true
                model: acciones
                delegate: QQC2.ItemDelegate {
                    required property var model
                    width: ListView.view.width
                    text: model.texto
                    icon.name: model.icono
                    enabled: model.habilitada
                    onClicked: acciones.ejecutar(model.nombre)
                    contentItem: RowLayout {
                        Kirigami.Icon { source: model.icono || "system-run"; implicitWidth: Kirigami.Units.iconSizes.small; implicitHeight: implicitWidth }
                        QQC2.Label { text: model.texto; Layout.fillWidth: true }
                        QQC2.Label { text: model.grupo; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
                        QQC2.Label { text: model.atajo; font: Kirigami.Theme.smallFont; color: Kirigami.Theme.disabledTextColor }
                        QQC2.Label { text: model.nombre; font: Kirigami.Theme.fixedWidthFont; color: Kirigami.Theme.disabledTextColor }
                    }
                }
            }
        }

        // 8. Formularios
        Pagina {
            titulo: "Formularios (Kirigami Addons FormCard)"
            texto: "Los diálogos y ajustes de los studios usan FormCard: campos, casillas, selectores y botones con la anatomía de las Preferencias del sistema."
            FormCard.FormCard {
                Layout.fillWidth: true
                FormCard.FormTextFieldDelegate { label: "Usuario de GitHub"; text: "achalmed" }
                FormCard.FormComboBoxDelegate { text: "Protocolo"; model: ["ssh", "https"] }
                FormCard.FormCheckDelegate { text: "Registrar los clonados en repos-config.yml"; checked: true }
                FormCard.FormButtonDelegate { text: "Carpeta destino"; description: "~/Documentos"; icon.name: "folder" }
            }
            QQC2.Label { text: "CampoRuta: un campo de ruta con su botón de elegir (FolderDialog o FileDialog); Intro o el diálogo emiten `aceptada`."; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            CampoRuta { Layout.fillWidth: true; texto: "~/Documentos"; nombreAccesible: "Carpeta de trabajo" }
            CampoRuta { Layout.fillWidth: true; carpeta: false; texto: "~/Documentos/web/_metadata.yml"; filtros: ["YAML (*.yml)"]; nombreAccesible: "Archivo de referencia" }
        }

        // 9. VistaTexto
        Pagina {
            titulo: "VistaTexto"
            texto: "Texto de solo lectura con mensaje de vacío: un documento en Markdown (fuente del sistema, líneas ajustadas, los enlaces abren fuera) o texto monoespaciado con el resaltado de KSyntaxHighlighting que se pida (`definicion`). El centro de una vista de documento o la pestaña de lectura de un panel de detalles."
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 14
                spacing: Kirigami.Units.largeSpacing
                VistaTexto {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    markdown: true
                    texto: "# HALLAZGOS\n\nCada `[+]` es una **hipótesis** hasta verificarla (manual §26).\n\n| hallazgo | severidad | estado |\n|---|---|---|\n| perfil antiguo en un foro | 🟡 media | verificado |\n| correo en una brecha de 2019 | 🔴 alta | contraseña rotada |\n\n- <https://haveibeenpwned.com/>"
                    nombreAccesible: "Documento de muestra"
                }
                VistaTexto {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    definicion: "Bash"
                    texto: "#!/usr/bin/env bash\n# fase12-usuario-correo.sh — dónde existen los usuarios\nset -euo pipefail\nfor u in \"${USUARIOS[@]}\"; do\n    sherlock \"$u\" --timeout 10\ndone\necho \"Listo → $SALIDA\""
                    nombreAccesible: "Texto de muestra"
                }
                VistaTexto {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    mensajeVacio: "Selecciona un archivo para leerlo"
                    iconoVacio: "document-preview"
                }
            }
        }

        // 10. ListaDiagnosticos
        Pagina {
            titulo: "ListaDiagnosticos"
            texto: "La lista de errores y avisos de una herramienta: nivel (icono y color semántico: error, aviso, información, tipografía), mensaje en varias líneas, archivo y línea; Intro o doble clic «va a» (`activada(fila)`); menú contextual; mensaje de vacío. Para la pestaña Problemas de un panel de detalles, donde una tabla no deja leer el mensaje entero."
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 14
                spacing: Kirigami.Units.largeSpacing
                ListaDiagnosticos {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    modelo: diagnosticos
                    nombreAccesible: "Problemas de muestra"
                    onActivada: fila => ventana.mensajes.mostrar("Ir a " + diagnosticos.fila(fila).archivo + ", línea " + diagnosticos.fila(fila).linea, "informacion")
                }
                ListaDiagnosticos {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 16; Layout.fillHeight: true
                    mensajeVacio: "Sin errores ni avisos"
                }
            }
        }

        // 11. Grafico
        Pagina {
            titulo: "Grafico"
            texto: "Un gráfico de líneas o de barras sobre org.kde.quickcharts: las series sobre una rejilla común de x, las etiquetas de los ejes, la rejilla, la leyenda, los puntos marcados, el equilibrio, las marcas y una anotación. Los colores de las series salen de la paleta de QuickCharts sobre el acento de Kirigami.Theme. Sin el módulo, muestra la imagen alternativa (un PNG) o el mensaje de vacío. La pestaña Resultados de Simuladores Studio."
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 16
                spacing: Kirigami.Units.largeSpacing
                Grafico {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    series: [{ nombre: "IS", y: [10, 7.5, 5, 2.5, 0] }, { nombre: "LM", y: [0, 2.5, 5, 7.5, 10] }]
                    etiquetasX: ["0", "250", "500", "750", "1 000"]
                    xMinimo: 0; xMaximo: 1000; yMinimo: 0; yMaximo: 10
                    equilibrio: ({ x: 500, y: 5, etiqueta: "E" })
                    marcas: [{ x: 500, etiqueta: "Y*" }]
                    etiquetaX: "Producto (Y)"; etiquetaY: "Tasa de interés (r)"; anotacion: "Y* = 500 · r* = 5,00"
                    nombreAccesible: "IS-LM de muestra"
                }
                Grafico {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 14; Layout.fillHeight: true
                    barras: ({ categorias: ["S", "T", "M", "I", "G", "X"], valores: [120, 90, 60, 200, 150, 250] })
                    yMinimo: 0; yMaximo: 275
                    etiquetaY: "Flujo (u. m.)"; anotacion: "filtraciones = inyecciones"
                    nombreAccesible: "Flujo circular de muestra"
                }
                Grafico {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 9; Layout.fillHeight: true
                    mensajeVacio: "Corre un escenario (F5) para ver sus curvas"
                }
            }
        }

        // 12. PaginaFormulario
        Pagina {
            titulo: "PaginaFormulario"
            texto: "Un formulario generado desde una lista de campos (la ficha de una herramienta) sobre Kirigami.FormLayout: un control por tipo (texto, multilínea, entero, decimal, opción, casilla, clave, color, ruta, carpeta), la ayuda debajo, el asterisco de lo obligatorio; `valores` es lo escrito (sin los vacíos) y `cambiado(clave, valor)` avisa de cada edición. Lo que un studio que arma pantallas desde fichas (Raphi) ya no escribe a mano."
            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing
                PaginaFormulario {
                    id: formularioMuestra
                    Layout.fillWidth: true
                    nombreAccesible: "Opciones de muestra"
                    campos: [
                        { clave: "nombre", etiqueta: "Nombre del archivo", tipo: "texto", defecto: "unido", ayuda: "sin «.pdf»" },
                        { clave: "hasta", etiqueta: "Hasta (MB)", tipo: "decimal", defecto: 10, minimo: 0 },
                        { clave: "calidad", etiqueta: "Calidad", tipo: "entero", defecto: 85, minimo: 10, maximo: 100 },
                        { clave: "formato", etiqueta: "A", tipo: "opcion", defecto: "jpg", opciones: [["jpg", "JPG"], ["png", "PNG"], ["webp", "WebP"]] },
                        { clave: "marcadores", etiqueta: "Un marcador por archivo", tipo: "casilla", defecto: true, ayuda: "para navegar el PDF unido" },
                        { clave: "color", etiqueta: "Color del sello", tipo: "color", defecto: "#9e2a2b" },
                        { clave: "texto", etiqueta: "Texto de la marca", tipo: "multilinea", marcador: "una línea por renglón" },
                        { clave: "clave", etiqueta: "Contraseña", tipo: "clave", obligatorio: true },
                        { clave: "destino", etiqueta: "Carpeta de salida", tipo: "carpeta" }
                    ]
                }
                VistaTexto {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 16
                    Layout.fillHeight: true
                    texto: JSON.stringify(formularioMuestra.valores, null, 1)
                    definicion: "JSON"
                    mensajeVacio: "Edita un campo: aquí aparecen los valores"
                    nombreAccesible: "Valores del formulario"
                }
            }
        }

        // 13. VentanaBase (3.0)
        Pagina {
            titulo: "VentanaBase"
            texto: "La ventana sin plantilla (3.0). Aporta solo lo común —la barra de menú desde el registro de acciones, la paleta (Ctrl+K), los mensajes, el diálogo de errores presentables, la confirmación de las operaciones de riesgo, «Acerca de», los ajustes y la geometría recordada— y deja el contenido libre: un lienzo, un editor con su visor, una cuadrícula de herramientas, un grafo de commits. Ninguna navegación lateral, tabla, panel de detalles ni consola impuestos. Esta galería es una VentanaStudio, que ahora es una distribución más construida sobre VentanaBase."
            RowLayout {
                spacing: Kirigami.Units.largeSpacing
                QQC2.Button {
                    text: "Abrir una ventana libre"
                    icon.name: "window-new"
                    onClicked: { const v = cVentanaLibre.createObject(null); v.show(); v.raise(); v.requestActivate() }
                }
                QQC2.Label { text: "Una VentanaBase con una cuadrícula de herramientas y su propia cabecera; sin paneles."; color: Kirigami.Theme.disabledTextColor; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            }
            Kirigami.FormLayout {
                Layout.fillWidth: true
                QQC2.Label { Kirigami.FormData.label: "Contenido:"; text: "lo que se declara dentro (con anchors.fill: parent), bajo los mensajes"; wrapMode: Text.WordWrap }
                QQC2.Label { Kirigami.FormData.label: "header · footer:"; text: "libres (VentanaStudio pone su barra de herramientas y su barra de estado)"; wrapMode: Text.WordWrap }
                QQC2.Label { Kirigami.FormData.label: "API:"; text: "confirmar(peticion, alAceptar) · error(descripcion, causa, recurso, accion, detalle) · notificar(texto, tipo) · paleta · mensajes"; wrapMode: Text.WordWrap }
                QQC2.Label { Kirigami.FormData.label: "Acciones:"; text: "estandar(nombre, paneles=False) para no registrar los conmutadores de paneles; los atajos, los de la disciplina"; wrapMode: Text.WordWrap }
            }
        }

        // 14. Escritorio y diálogos (3.0)
        Pagina {
            titulo: "Escritorio y diálogos"
            texto: "Tres operaciones distintas que no se confunden: abrir un archivo con su aplicación (Okular, el editor elegido…), mostrarlo en Dolphin señalado, abrir su carpeta. Elegir archivos o carpetas es otra cosa: ElegirArchivos, ElegirCarpeta y GuardarComo usan el diálogo del escritorio, que con la QApplication de Aplicacion es el de KDE (lugares de Dolphin, vista previa, filtros). Hablan en rutas locales: una carpeta con espacio vuelve con su espacio."
            property string elegido: ""
            id: paginaEscritorio
            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                QQC2.Button { text: "Elegir archivos…"; icon.name: "document-open"; onClicked: dlgArchivos.abrir("") }
                QQC2.Button { text: "Elegir carpeta…"; icon.name: "folder-open"; onClicked: dlgCarpeta.abrir("") }
                QQC2.Button { text: "Guardar como…"; icon.name: "document-save-as"; onClicked: dlgGuardar.abrir("", "informe de muestra.md") }
            }
            Kirigami.FormLayout {
                Layout.fillWidth: true
                QQC2.Label { Kirigami.FormData.label: "Elegido:"; text: paginaEscritorio.elegido || "—"; font: Kirigami.Theme.fixedWidthFont; wrapMode: Text.WrapAnywhere; Layout.maximumWidth: Kirigami.Units.gridUnit * 30 }
                RowLayout {
                    Kirigami.FormData.label: "Con lo elegido:"
                    QQC2.Button { text: "Abrir con su aplicación"; icon.name: "document-open"; enabled: paginaEscritorio.elegido !== ""; onClicked: escritorio.abrirConAplicacion(paginaEscritorio.elegido) }
                    QQC2.Button { text: "Mostrar en Dolphin"; icon.name: "system-file-manager"; enabled: paginaEscritorio.elegido !== ""; onClicked: escritorio.mostrarEnDolphin(paginaEscritorio.elegido) }
                    QQC2.Button { text: "Abrir la carpeta"; icon.name: "folder-open"; enabled: paginaEscritorio.elegido !== ""; onClicked: escritorio.abrirCarpeta(paginaEscritorio.elegido) }
                }
                QQC2.Button { Kirigami.FormData.label: "Lo que no existe:"; text: "Mostrar en Dolphin una ruta borrada"; icon.name: "dialog-warning"; onClicked: escritorio.mostrarEnDolphin("/tmp/gui-comun-galeria/ya no existe.pdf") }
                CampoRuta { Kirigami.FormData.label: "CampoRuta:"; carpeta: false; filtros: [{ nombre: "Documentos", patrones: ["*.pdf", "*.md", "*.tex"] }]; Layout.preferredWidth: Kirigami.Units.gridUnit * 24; onAceptada: texto => paginaEscritorio.elegido = texto }
            }
            ElegirArchivos { id: dlgArchivos; multiple: true; filtros: [{ nombre: "Documentos", patrones: ["*.pdf", "*.md", "*.tex"] }, "Imágenes (*.png *.jpg *.svg)"]; onElegidos: rutas => paginaEscritorio.elegido = rutas.join("\n") ; onElegido: ruta => Qt.callLater(() => paginaEscritorio.elegido = ruta) }
            ElegirCarpeta { id: dlgCarpeta; onElegida: ruta => paginaEscritorio.elegido = ruta }
            GuardarComo { id: dlgGuardar; sufijo: "md"; filtros: ["Markdown (*.md)"]; onElegido: ruta => paginaEscritorio.elegido = ruta }
        }

        // 15. Errores presentables (3.0)
        Pagina {
            titulo: "Errores presentables"
            texto: "Un error se presenta con su descripción, la causa probable, el archivo o recurso afectado, la acción recomendada y el detalle técnico desplegable; la consola sigue teniendo toda la salida, pero nadie tiene que leerla para entender qué pasó. Desde Python: aplicacion.error(…) o errores.desde_excepcion(exc, …); Tareas presenta uno cuando una tarea falla (error=False lo omite). La ventana los muestra uno detrás de otro en DialogoError; TarjetaError pinta el mismo error dentro de una página, como aquí."
            RowLayout {
                spacing: Kirigami.Units.smallSpacing
                QQC2.Button { text: "Presentar un error"; icon.name: "dialog-error"; onClicked: ventana.error("No se pudo sincronizar «yachay»", "La rama local y origin han divergido.", "~/Documentos/yachay", "Traiga los cambios (pull), resuelva los conflictos y vuelva a enviar.", "$ git push\nTo github.com:usuario/yachay.git\n ! [rejected]        main -> main (non-fast-forward)\nerror: failed to push some refs") }
                QQC2.Button { text: "Una tarea que falla"; icon.name: "system-run"; onClicked: acciones.ejecutar("galeria.fallar") }
                QQC2.Button { text: "Tres seguidos"; icon.name: "edit-copy"; onClicked: { for (let i = 1; i <= 3; i++) ventana.error("Error de muestra " + i + " de 3", "Para ver la cola.", "", "Pulse «Siguiente».", "") } }
            }
            Kirigami.Card {
                Layout.fillWidth: true
                Layout.maximumWidth: Kirigami.Units.gridUnit * 36
                contentItem: TarjetaError {
                    error: ({ descripcion: "No se pudo compilar «articulo.tex»", causa: "LuaLaTeX no encontró la orden \\comandoquenoexiste.", recurso: "~/Documentos/escritura/articulo/articulo.tex", accion: "Corrija la línea 41 o defina la orden en el preámbulo.", detalle: "! Undefined control sequence.\nl.41 \\comandoquenoexiste\n\n(código de salida 1)", nivel: "error" })
                }
            }
        }

        // 16. Operaciones (3.0)
        Pagina {
            titulo: "Operaciones"
            texto: "Toda operación declara su estado: lectura, simulación, preparación, escritura, instalación, publicación o eliminación. Las tres últimas piden siempre confirmación, con sus consecuencias redactadas y el botón que dice qué hace; una escritura que sobrescribe la pide con confirmar=True. Un éxito no es una verificación: con verificar=, la tarea comprueba su resultado y lo notifica aparte. Los atajos son los de cada disciplina: la base no impone ninguno (ni F5)."
            ColumnLayout {
                spacing: Kirigami.Units.smallSpacing
                Repeater {
                    model: [
                        { n: "Lectura", i: "document-preview", c: "no", a: "" }, { n: "Simulación", i: "view-preview", c: "no", a: "" },
                        { n: "Preparación", i: "document-edit", c: "no", a: "" }, { n: "Escritura", i: "document-save", c: "si sobrescribe", a: "galeria.escribir" },
                        { n: "Instalación", i: "run-install", c: "siempre", a: "galeria.instalar" }, { n: "Publicación", i: "document-send", c: "siempre", a: "galeria.publicar" },
                        { n: "Eliminación", i: "edit-delete", c: "siempre", a: "galeria.eliminar" }
                    ]
                    delegate: RowLayout {
                        required property var modelData
                        spacing: Kirigami.Units.smallSpacing
                        Kirigami.Icon { source: modelData.i; implicitWidth: Kirigami.Units.iconSizes.smallMedium; implicitHeight: implicitWidth }
                        QQC2.Label { text: modelData.n; Layout.preferredWidth: Kirigami.Units.gridUnit * 6 }
                        QQC2.Label { text: "confirmación: " + modelData.c; color: Kirigami.Theme.disabledTextColor; Layout.preferredWidth: Kirigami.Units.gridUnit * 10 }
                        BotonAccion { visible: modelData.a !== ""; accion: modelData.a ? acciones.accion(modelData.a) : null }
                    }
                }
            }
            QQC2.Label { text: "Escribir verifica bien; instalar termina pero su verificación no pasa (error presentable); publicar falla con «no se pudo resolver el servidor»; eliminar no borra nada (es una muestra)."; color: Kirigami.Theme.disabledTextColor; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        }

        // 17. VistaComparacion (3.1)
        Pagina {
            titulo: "VistaComparacion"
            texto: "La diferencia de un archivo lado a lado (Git, Dotfiles y Lliphi tenían cada uno su copia): el archivo y sus cifras, qué es cada lado y sus notas, las filas con números de línea y las líneas cambiadas emparejadas. Cada trozo lleva los botones que el studio pida (accionesTrozo → trozoPedido(clave, trozo)); con «seleccionable», un clic elige una línea (Ctrl o Mayús para varias): preparar líneas sueltas. Las filas: gui_comun.diferencias (analizar o comparar)."
            VistaComparacion {
                id: muestraDiferencia
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 16
                diferencia: diferenciaMuestra
                seleccionable: true
                accionesTrozo: [{ clave: "aplicar", texto: "Usar lo generado", icono: "dialog-ok-apply" }]
                onTrozoPedido: (clave, trozo) => ventana.mensajes.mostrar("«" + clave + "» en el trozo " + (trozo + 1) + " (muestra: no se escribe nada).", "informacion")
            }
            QQC2.Label { text: "Elegidas: " + JSON.stringify(muestraDiferencia.filasElegidas); color: Kirigami.Theme.disabledTextColor }
        }

        // 18. EditorTexto (3.1)
        Pagina {
            titulo: "EditorTexto y BarraBuscarReemplazar"
            texto: "El editor de LaTeX Studio (Quarto lo copió): resaltado de KSyntaxHighlighting claro u oscuro según el tema, números de línea, comentar la selección con el comentario del lenguaje, ir a línea, autocompletado si el studio da la función, Ctrl+clic con su señal. Nunca escribe solo: guardar() lo pide el studio (Ctrl+S) al controlador (gui_comun.editor), que no pisa un cambio hecho fuera. La barra busca y reemplaza con expresiones regulares de Python (Ctrl+Z deshace)."
            ColumnLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 18
                spacing: 0
                RowLayout {
                    Layout.fillWidth: true
                    QQC2.Button { text: "Buscar"; icon.name: "edit-find"; onClicked: busqueda.abrir(false) }
                    QQC2.Button { text: "Reemplazar"; icon.name: "edit-find-replace"; onClicked: busqueda.abrir(true) }
                    QQC2.Button { text: "Comentar"; icon.name: "format-text-code"; onClicked: editorMuestra.comentar() }
                    QQC2.Button { text: "Ir a la línea 6"; onClicked: editorMuestra.irALinea(6, 0) }
                    Item { Layout.fillWidth: true }
                    QQC2.Label { text: "línea " + editorMuestra.lineaActual + ", columna " + (editorMuestra.columnaActual + 1) + (editorMuestra.modificado ? " · modificado" : ""); color: Kirigami.Theme.disabledTextColor }
                }
                EditorTexto {
                    id: editorMuestra
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    controlador: editor
                    ruta: articuloMuestra
                    definicion: "LaTeX"
                    Component.onCompleted: cargar()
                    onCtrlClic: (linea, columna) => ventana.mensajes.mostrar("Ctrl+clic en la línea " + linea + " (en LaTeX: ir al PDF).", "informacion")
                }
                BarraBuscarReemplazar {
                    id: busqueda
                    Layout.fillWidth: true
                    editor: editorMuestra
                    onReemplazados: n => ventana.mensajes.mostrar(n + " reemplazos (Ctrl+Z los deshace).", "informacion")
                }
            }
        }

        // 19. VistaPdf (3.1)
        Pagina {
            titulo: "VistaPdf"
            texto: "Un PDF integrado (de LaTeX Studio; Raphi y Quarto lo necesitaban): con QtQuick.Pdf, Qt pinta cada página; sin él, pdftoppm las renderiza por demanda a la resolución del zoom, en hilos y con una caché acotada. Miniaturas, zoom con Ctrl+rueda, ajustar al ancho, recargar conservando la página, abrir con su aplicación. Doble clic: dobleClic(pagina, x, y) en puntos (SyncTeX en LaTeX); marcarRecuadro marca una zona. 3.2, con QtPdf: arrastrar selecciona el texto (Ctrl+C, Ctrl+A, Esc; clic derecho, el menú), los enlaces se siguen (el interno lleva a la página 2; el externo, solo web y correo, lo abre el escritorio) y la lupa busca («cometa»: Intro y Mayús+Intro saltan)."
            QQC2.Label { text: "Motor: " + visor.motor + (visor.motor === "qtpdf" ? " (QtQuick.Pdf: selección, enlaces y búsqueda)" : " (pdftoppm: sin selección, enlaces ni búsqueda)") + (vistaPdfMuestra.textoSeleccionado ? " · seleccionado: «" + vistaPdfMuestra.textoSeleccionado + "»" : ""); color: Kirigami.Theme.disabledTextColor; elide: Text.ElideRight; Layout.fillWidth: true }
            VistaPdf {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 20
                id: vistaPdfMuestra
                visor: studio.visor
                textoPunto: "Mostrar este punto (muestra)"
                barraExtra: [ QQC2.ToolButton { icon.name: "edit-find"; text: "Marcar un recuadro"; display: QQC2.AbstractButton.IconOnly; Accessible.name: text; onClicked: studio.visor.marcarRecuadro(2, 72, 100, 220, 30) } ]
                onDobleClic: (pagina, x, y) => ventana.mensajes.mostrar("Doble clic en la página " + pagina + " (" + Math.round(x) + ", " + Math.round(y) + " pt).", "informacion")
            }
        }

        // 20. ListaErrores (3.1)
        Pagina {
            titulo: "ListaErrores"
            texto: "Errores y avisos como errores presentables, en lista (de LaTeX Studio): título comprensible, archivo y línea, causa probable, qué hacer y el detalle técnico desplegable. Un clic o Intro: elegido(indice), ir a la línea. Arriba, lo que el studio ponga (sus filtros)."
            ListaErrores {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 16
                modelo: problemas
                cabecera: [ QQC2.Label { text: "3 problemas"; Layout.fillWidth: true }, QQC2.ToolButton { icon.name: "tools-check-spelling"; text: "Revisar"; Accessible.name: text } ]
                onElegido: i => ventana.mensajes.mostrar("Ir a " + problemas.fila(i).ubicacion + ":" + problemas.fila(i).linea, "informacion")
            }
        }

        // 21. Pasos (3.1)
        Pagina {
            titulo: "Pasos de una escritura y estados"
            texto: "PasosEscritura: los seis pasos de una escritura (Plan · Afectados · Conflictos · Ejecutar · Verificar · Informe), que Filesystem y Lliphi dibujaban igual; gui_comun.pasos da el plan, las cuentas, la verificación y el informe en Markdown. LineaPasos: los pasos de un proceso que ocurre fuera (la puerta de escritura de Biblioteca, las fases de Huella) con su estado. EtiquetaNivel: el nivel semántico en una etiqueta."
            property int pasoActual: 2
            id: paginaPasos
            PasosEscritura {
                Layout.fillWidth: true
                alcanzado: 4
                actual: paginaPasos.pasoActual
                cuentas: cuentasMuestra
                onElegido: paso => paginaPasos.pasoActual = paso
            }
            QQC2.Label { text: planMuestra.descripcion + " · " + planMuestra.nAfectados + " afectados, " + planMuestra.nConflictos + " conflicto"; wrapMode: Text.WordWrap; Layout.fillWidth: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: Kirigami.Units.gridUnit
                LineaPasos { Layout.preferredWidth: Kirigami.Units.gridUnit * 22; titulo: "La puerta de escritura"; resumen: "respaldando"; pasos: lineaMuestra }
                Flow {
                    Layout.fillWidth: true
                    spacing: Kirigami.Units.smallSpacing
                    Repeater {
                        model: [["instalado", "positivo", "data-success"], ["con cambios", "neutro", ""], ["conflicto", "negativo", "data-warning"], ["en curso", "activo", ""], ["sin generar", "inactivo", ""]]
                        delegate: EtiquetaNivel { required property var modelData; text: modelData[0]; nivel: modelData[1]; icono: modelData[2] }
                    }
                }
            }
        }

        // 22. GraficoXY (3.1)
        Pagina {
            titulo: "GraficoXY y PaletaCategorica"
            texto: "El gráfico de Simuladores Studio, dibujado con Canvas: cada línea con su propio x (sin remuestrear), barras, puntos, equilibrio con guías, líneas de referencia, la base punteada debajo, el valor bajo el cursor y la marca de un resultado sin verificar. Los colores son roles con significado (azul, rojo, verde…: gui_comun.paleta) que PaletaCategorica pinta con el tema; para categorías sin significado, el acento girado en séptimos."
            RowLayout {
                Layout.fillWidth: true
                Layout.preferredHeight: Kirigami.Units.gridUnit * 16
                spacing: Kirigami.Units.largeSpacing
                GraficoXY {
                    Layout.fillWidth: true; Layout.fillHeight: true
                    datos: ({ lineas: [{ nombre: "IS", rol: "azul", x: [0, 250, 500, 750, 1000], y: [10, 7.5, 5, 2.5, 0] },
                                       { nombre: "LM", rol: "rojo", x: [0, 1000], y: [0, 10] }],
                              equilibrio: { x: 500, y: 5 }, verticales: [{ x: 600, nombre: "Y potencial", rol: "verde" }],
                              limites: { xMin: 0, xMax: 1000, yMin: 0, yMax: 10 }, etiquetaX: "Producto (Y)", etiquetaY: "Tasa de interés (r)",
                              anotacion: "Y* = 500 · r* = 5,00" })
                    base: ({ lineas: [{ nombre: "IS₀", rol: "morado", x: [0, 800], y: [8, 0] }], limites: { xMin: 0, xMax: 1000, yMin: 0, yMax: 10 } })
                    nombreAccesible: "IS-LM de muestra"
                }
                ColumnLayout {
                    Layout.preferredWidth: Kirigami.Units.gridUnit * 12
                    PaletaCategorica { id: paletaMuestra }
                    Repeater {
                        model: ["azul", "rojo", "verde", "dorado", "morado", "cian", "gris"]
                        delegate: RowLayout {
                            required property string modelData
                            required property int index
                            Rectangle { implicitWidth: Kirigami.Units.gridUnit; implicitHeight: implicitWidth; color: paletaMuestra.rol(modelData); radius: Kirigami.Units.cornerRadius }
                            Rectangle { implicitWidth: Kirigami.Units.gridUnit; implicitHeight: implicitWidth; color: paletaMuestra.indice(index); radius: Kirigami.Units.cornerRadius }
                            QQC2.Label { text: modelData + " · categoría " + (index + 1) }
                        }
                    }
                }
            }
        }

        // 23. Tema
        Pagina {
            id: paginaOpciones
            titulo: "Opciones y barra flotante"
            texto: "OpcionColor: una opción en píldora con su punto de color (un dato), que se tiñe al pasar el ratón, va rellena cuando es la elegida y lleva un borde doble con el foco del teclado; la ayuda dice su atajo. GrupoOpciones: el pozo tenue que las agrupa. BarraFlotante: el contenedor con radio, borde y sombra del tema que flota sobre el contenido (la barra de la selección de Ñawinchay). Aquí los colores son los semánticos del tema; en un studio llegan del modelo."
            property string elegida: "positivo"
            Item {
                Layout.fillWidth: true
                implicitHeight: Kirigami.Units.gridUnit * 7
                Rectangle {          // una «hoja» de muestra bajo la barra
                    anchors.fill: parent
                    color: Kirigami.Theme.alternateBackgroundColor
                    radius: Kirigami.Units.cornerRadius
                }
                BarraFlotante {
                    anchors.centerIn: parent
                    contentItem: RowLayout {
                        spacing: Kirigami.Units.smallSpacing * 2
                        GrupoOpciones {
                            titulo: "Marcar como"
                            Repeater {
                                model: [
                                    { clave: "positivo", texto: "Hecho", color: Kirigami.Theme.positiveTextColor },
                                    { clave: "neutro", texto: "En curso", color: Kirigami.Theme.neutralTextColor },
                                    { clave: "negativo", texto: "Bloqueado", color: Kirigami.Theme.negativeTextColor },
                                    { clave: "activo", texto: "Revisar", color: Kirigami.Theme.activeTextColor }
                                ]
                                delegate: OpcionColor {
                                    required property var modelData
                                    required property int index
                                    text: modelData.texto
                                    color: modelData.color
                                    atajo: "Alt+" + (index + 1)
                                    descripcion: "Marcar como «" + modelData.texto.toLowerCase() + "»"
                                    elegida: paginaOpciones.elegida === modelData.clave
                                    onClicked: paginaOpciones.elegida = modelData.clave
                                }
                            }
                        }
                        QQC2.ToolButton { text: "Nota…"; icon.name: "document-edit" }
                        QQC2.ToolButton { text: "Copiar"; icon.name: "edit-copy" }
                    }
                }
            }
        }
        // 24. Indicadores y medidas (4.6)
        Pagina {
            id: paginaIndicadores
            titulo: "Indicadores y medidas"
            texto: "Las cifras de una página van en una tira (TiraIndicadores), no en tarjetas: texto alineado, separado por una línea fina, con su variación en el color de su nivel y su tendencia (TrazoTendencia). Una cifra interactiva lleva a donde se explica. BarraMedida dice cuánto de un todo en una celda o junto a un texto y cambia sola de nivel al pasar sus umbrales; AnilloProgreso, una sola proporción por vista. Lo que se acaba de hacer y se puede deshacer se dice en la barra de estado, con su botón."
            property string ultima: ""
            TiraIndicadores {
                Layout.fillWidth: true
                indicadores: [
                    { clave: "libros", valor: "1 284", rotulo: "Libros en la biblioteca", detalle: "+12 este mes", nivel: "positivo", tendencia: [3, 4, 4, 6, 5, 8, 9], interactiva: true, ayuda: "Ver los libros añadidos este mes" },
                    { clave: "fichas", valor: "97", rotulo: "Fichas por verificar", detalle: "−8 desde el lunes", nivel: "positivo", tendencia: [14, 13, 13, 11, 9, 8, 6], interactiva: true },
                    { clave: "conflictos", valor: "3", rotulo: "Conflictos de sincronización", detalle: "2 nuevos hoy", nivel: "negativo", tendencia: [0, 0, 1, 1, 1, 3], interactiva: true },
                    { clave: "lectura", valor: "6 h 40 min", rotulo: "Lectura esta semana", detalle: "igual que la anterior" }
                ]
                onPulsado: clave => paginaIndicadores.ultima = clave
            }
            QQC2.Label {
                text: paginaIndicadores.ultima === "" ? "Pulsa una cifra (o llega a ella con Tab y pulsa Intro)." : "Elegida: " + paginaIndicadores.ultima
                color: Kirigami.Theme.disabledTextColor
                font: Kirigami.Theme.smallFont
            }
            Kirigami.Separator { Layout.fillWidth: true }
            RowLayout {
                Layout.fillWidth: true
                spacing: Diseno.seccion
                AnilloProgreso { valor: 0.62; rotulo: "leído" }
                AnilloProgreso { valor: 0.91; aviso: 0.8; critico: 0.9; texto: "22 GB"; rotulo: "libres" }
                Kirigami.FormLayout {
                    Layout.fillWidth: true
                    BarraMedida { Kirigami.FormData.label: "Documentos:"; valor: 0.34; texto: "82 GB"; descripcion: "Documentos" }
                    BarraMedida { Kirigami.FormData.label: "Cachés:"; valor: 0.84; aviso: 0.8; critico: 0.9; texto: "84 %"; descripcion: "Cachés" }
                    BarraMedida { Kirigami.FormData.label: "Disco:"; valor: 0.91; aviso: 0.8; critico: 0.9; texto: "91 %"; descripcion: "Disco" }
                    BarraMedida { Kirigami.FormData.label: "Copia al SSD:"; valor: 1; nivel: "positivo"; texto: "al día"; descripcion: "Copia" }
                }
            }
            Kirigami.Separator { Layout.fillWidth: true }
            RowLayout {
                spacing: Diseno.separacion
                QQC2.Button {
                    text: "Mover 3 archivos a la papelera"
                    icon.name: "edit-delete"
                    onClicked: ventana.mensajes.mostrarPista("3 archivos a la papelera", { texto: "Deshacer", icono: "edit-undo", ejecutar: () => ventana.mensajes.mostrarPista("Devueltos a su carpeta") })
                }
                QQC2.Label { text: "La pista y su botón «Deshacer» aparecen en la barra de estado."; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
            }
            Kirigami.FormLayout {
                QQC2.Label { Kirigami.FormData.label: "Espacio:"; text: "fino " + Diseno.fino + " · ajustado " + Diseno.ajustado + " · separación " + Diseno.separacion + " · holgado " + Diseno.holgado + " · sección " + Diseno.seccion }
                QQC2.Label { Kirigami.FormData.label: "Filas:"; text: "compacta " + Diseno.altoFila("compacta") + " · normal " + Diseno.altoFila("normal") + " · amplia " + Diseno.altoFila("amplia") + " px" }
                QQC2.Label { Kirigami.FormData.label: "Movimiento:"; text: "breve " + Diseno.breve + " · medio " + Diseno.medio + " · largo " + Diseno.largo + " ms" }
                QQC2.Label { Kirigami.FormData.label: "Forma:"; text: "radio " + Diseno.radio + " · ancho de lectura " + Diseno.anchoLectura + " px" }
            }
        }
        Pagina {
            titulo: "Tema y unidades"
            texto: "Cero colores propios: todo sale de Kirigami.Theme (el esquema del usuario) y Kirigami.Units."
            Flow {
                Layout.fillWidth: true
                spacing: Kirigami.Units.largeSpacing
                Repeater {
                    model: [
                        { n: "textColor", c: Kirigami.Theme.textColor }, { n: "disabledTextColor", c: Kirigami.Theme.disabledTextColor },
                        { n: "highlightColor", c: Kirigami.Theme.highlightColor }, { n: "positiveTextColor", c: Kirigami.Theme.positiveTextColor },
                        { n: "neutralTextColor", c: Kirigami.Theme.neutralTextColor }, { n: "negativeTextColor", c: Kirigami.Theme.negativeTextColor },
                        { n: "activeTextColor", c: Kirigami.Theme.activeTextColor }, { n: "linkColor", c: Kirigami.Theme.linkColor },
                        { n: "backgroundColor", c: Kirigami.Theme.backgroundColor }, { n: "alternateBackgroundColor", c: Kirigami.Theme.alternateBackgroundColor }
                    ]
                    delegate: ColumnLayout {
                        required property var modelData
                        Rectangle { width: Kirigami.Units.gridUnit * 4; height: Kirigami.Units.gridUnit * 2; color: modelData.c; border.color: Kirigami.Theme.disabledTextColor; radius: Kirigami.Units.cornerRadius }
                        QQC2.Label { text: modelData.n; font: Kirigami.Theme.smallFont }
                    }
                }
            }
            Kirigami.FormLayout {
                QQC2.Label { Kirigami.FormData.label: "defaultFont:"; text: Kirigami.Theme.defaultFont.family + " " + Kirigami.Theme.defaultFont.pointSize }
                QQC2.Label { Kirigami.FormData.label: "smallFont:"; text: Kirigami.Theme.smallFont.family + " " + Kirigami.Theme.smallFont.pointSize; font: Kirigami.Theme.smallFont }
                QQC2.Label { Kirigami.FormData.label: "fixedWidthFont:"; text: Kirigami.Theme.fixedWidthFont.family; font: Kirigami.Theme.fixedWidthFont }
                QQC2.Label { Kirigami.FormData.label: "gridUnit:"; text: Kirigami.Units.gridUnit + " px · smallSpacing " + Kirigami.Units.smallSpacing + " · largeSpacing " + Kirigami.Units.largeSpacing }
                QQC2.Label { Kirigami.FormData.label: "iconSizes:"; text: Kirigami.Units.iconSizes.small + " · " + Kirigami.Units.iconSizes.smallMedium + " · " + Kirigami.Units.iconSizes.medium + " · " + Kirigami.Units.iconSizes.large }
            }
        }
    }

    detalles: PanelDetalles {
        titulo: tabla.filaActual >= 0 ? repos.data(repos.index(tabla.filaActual, 0)) : ""
        subtitulo: titulo ? "~/Documentos/" + titulo : ""
        icono: "folder-git"
        accionesCabecera: [acciones.accion("repo.obtener"), acciones.accion("repo.enviar")]
        pestanas: [{ titulo: "Resumen" }, { titulo: "Cambios", contador: cambios.filas }, { titulo: "Historial" }, { titulo: "Ramas" }]
        pestanaActual: 1
        mensajeVacio: "Selecciona un repositorio para ver sus detalles"
        Kirigami.FormLayout {
            Layout.margins: Kirigami.Units.largeSpacing
            QQC2.Label { Kirigami.FormData.label: "Rama:"; text: tabla.filaActual >= 0 ? repos.data(repos.index(tabla.filaActual, 1)) : "" }
            QQC2.Label { Kirigami.FormData.label: "Estado:"; text: tabla.filaActual >= 0 ? repos.data(repos.index(tabla.filaActual, 2)) : "" }
            QQC2.Label { Kirigami.FormData.label: "Último commit:"; text: tabla.filaActual >= 0 ? repos.data(repos.index(tabla.filaActual, 6)) : "" }
        }
        ListaCambios {}
        ListaHistorial {}
        Kirigami.PlaceholderMessage { text: "Ramas y etiquetas"; explanation: "main · wip/2026-11-01-qml · 2 etiquetas"; icon.name: "vcs-branch" }
    }

    inferior: PanelInferior { consola: studio.consola }

    // ---- la ventana libre de la página VentanaBase: ni navegación, ni tabla, ni detalles, ni consola ----
    Component {
        id: cVentanaLibre
        VentanaBase {
            id: libre
            title: "Ventana libre (VentanaBase)"
            width: 960; height: 600
            acciones: studio.accionesLibre
            tareas: studio.tareas
            descripcion: "Una VentanaBase de muestra: el contenido es una cuadrícula de herramientas con su propia cabecera."
            claveAjustes: "ventana-libre"
            onClosing: libre.destroy()
            header: QQC2.ToolBar {
                RowLayout {
                    anchors.fill: parent
                    Kirigami.SearchField { id: buscarHerramienta; Layout.preferredWidth: Kirigami.Units.gridUnit * 16; placeholderText: "Buscar herramienta" }
                    Item { Layout.fillWidth: true }
                    BotonAccion { accion: studio.accionesLibre.accion("lienzo.procesar") }
                }
            }
            Kirigami.CardsLayout {
                anchors { left: parent.left; right: parent.right; top: parent.top; margins: Kirigami.Units.largeSpacing }
                Repeater {
                    model: [["Unir PDF", "pdf-merge", "Documentos"], ["Comprimir", "archive-insert", "Documentos"], ["Transcribir", "audio-x-generic", "Audio"],
                            ["Recortar vídeo", "video-x-generic", "Vídeo"], ["Convertir imagen", "image-x-generic", "Imágenes"], ["Receta por lotes", "system-run", "Automatización"]]
                        .filter(h => h[0].toLowerCase().includes(buscarHerramienta.text.toLowerCase()))
                    delegate: Kirigami.Card {
                        required property var modelData
                        banner.title: modelData[0]
                        banner.titleIcon: modelData[1]
                        contentItem: QQC2.Label { text: modelData[2]; color: Kirigami.Theme.disabledTextColor }
                    }
                }
            }
        }
    }

    // ---- piezas de la galería ----
    component Pagina: QQC2.ScrollView {
        id: pagina
        property string titulo
        property string texto
        default property alias contenido: cuerpo.data
        contentWidth: availableWidth
        ColumnLayout {
            id: cuerpo
            width: pagina.availableWidth - Kirigami.Units.largeSpacing * 2
            x: Kirigami.Units.largeSpacing
            y: Kirigami.Units.largeSpacing
            spacing: Kirigami.Units.largeSpacing
            Kirigami.Heading { level: 2; text: pagina.titulo }
            QQC2.Label { text: pagina.texto; wrapMode: Text.WordWrap; Layout.fillWidth: true }
        }
    }
    component ListaCambios: ColumnLayout {
        spacing: 0
        ListView {
            Layout.fillWidth: true; Layout.fillHeight: true
            clip: true
            model: cambios
            delegate: QQC2.ItemDelegate {
                required property string tipo
                required property string ruta
                required property string detalle
                width: ListView.view.width
                contentItem: RowLayout {
                    spacing: Kirigami.Units.smallSpacing
                    QQC2.Label { text: tipo; font.family: Kirigami.Theme.fixedWidthFont.family; font.bold: true; Layout.preferredWidth: Kirigami.Units.gridUnit
                                 color: tipo === "M" ? Kirigami.Theme.neutralTextColor : tipo === "?" ? Kirigami.Theme.disabledTextColor : Kirigami.Theme.positiveTextColor }
                    QQC2.Label { text: ruta; Layout.fillWidth: true; elide: Text.ElideMiddle }
                    QQC2.Label { text: detalle; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
                }
            }
        }
        Kirigami.Separator { Layout.fillWidth: true }
        RowLayout {
            Layout.fillWidth: true
            Layout.margins: Kirigami.Units.smallSpacing
            QQC2.TextField { Layout.fillWidth: true; placeholderText: "Mensaje del commit (Ctrl+Intro)" }
            QQC2.Button { text: "Confirmar"; icon.name: "vcs-commit" }
        }
    }
    component ListaHistorial: ListView {
        clip: true
        model: historial
        delegate: QQC2.ItemDelegate {
            required property string hash
            required property string mensaje
            required property string hace
            width: ListView.view.width
            contentItem: RowLayout {
                spacing: Kirigami.Units.smallSpacing
                QQC2.Label { text: hash; font.family: Kirigami.Theme.fixedWidthFont.family; color: Kirigami.Theme.disabledTextColor }
                QQC2.Label { text: mensaje; Layout.fillWidth: true; elide: Text.ElideRight }
                QQC2.Label { text: hace; color: Kirigami.Theme.disabledTextColor; font: Kirigami.Theme.smallFont }
            }
        }
    }
}
