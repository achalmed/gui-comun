"""gui_comun/simbolos.py — el catálogo de símbolos matemáticos de LaTeX para un panel con búsqueda (4.5).

Lo que en TeXstudio son las pestañas de símbolos: griegas, operadores, relaciones, flechas, delimitadores, funciones,
letras y acentos, con su glifo Unicode (se ven sin imágenes y con la tinta del tema), su orden y su nombre en español.
`Simbolos` recuerda en QSettings los favoritos y los más usados. Sirve para `.tex` y para las fórmulas de un `.qmd`.

    simbolos = Simbolos(); app.exponer("simbolos", simbolos)      # PanelSimbolos { controlador: studio.simbolos }
"""

from __future__ import annotations

import json
import re
import unicodedata

from gui_comun.qt import QObject, QSettings, Property, Signal, Slot

# categoría → "glifo orden nombre" por línea (el nombre es opcional: si falta, se busca por la orden)
_DATOS = {
    "Griegas": """
α \\alpha alfa|β \\beta|γ \\gamma gama|δ \\delta|ε \\varepsilon épsilon|ϵ \\epsilon épsilon|ζ \\zeta|η \\eta|θ \\theta|ϑ \\vartheta
ι \\iota|κ \\kappa|λ \\lambda|μ \\mu mu|ν \\nu|ξ \\xi|π \\pi|ϖ \\varpi|ρ \\rho|ϱ \\varrho|σ \\sigma|ς \\varsigma|τ \\tau|υ \\upsilon
φ \\varphi fi|ϕ \\phi fi|χ \\chi ji|ψ \\psi|ω \\omega|Γ \\Gamma gama|Δ \\Delta|Θ \\Theta|Λ \\Lambda|Ξ \\Xi|Π \\Pi|Σ \\Sigma|Υ \\Upsilon
Φ \\Phi fi|Ψ \\Psi|Ω \\Omega""",
    "Operadores": """
∑ \\sum suma sumatoria|∏ \\prod producto|∐ \\coprod coproducto|∫ \\int integral|∬ \\iint integral doble|∭ \\iiint integral triple
∮ \\oint integral de contorno|± \\pm más menos|∓ \\mp menos más|× \\times por|÷ \\div dividido|· \\cdot punto por|∗ \\ast asterisco
⋆ \\star estrella|∘ \\circ composición|• \\bullet viñeta|⊕ \\oplus suma directa|⊖ \\ominus|⊗ \\otimes producto tensorial kronecker
⊘ \\oslash|⊙ \\odot hadamard|∩ \\cap intersección|∪ \\cup unión|⋂ \\bigcap intersección|⋃ \\bigcup unión|∧ \\wedge y conjunción
∨ \\vee o disyunción|⊎ \\uplus|⊓ \\sqcap|⊔ \\sqcup|∖ \\setminus diferencia de conjuntos|∂ \\partial derivada parcial
∇ \\nabla gradiente|√ \\sqrt{%|} raíz|† \\dagger daga|‡ \\ddagger|∔ \\dotplus|⊞ \\boxplus|⊠ \\boxtimes""",
    "Relaciones": """
≤ \\leq menor o igual|≥ \\geq mayor o igual|≠ \\neq distinto|≈ \\approx aproximado|≡ \\equiv idéntico equivalente|∼ \\sim semejante distribuye
≃ \\simeq|≅ \\cong congruente|∝ \\propto proporcional|≪ \\ll mucho menor|≫ \\gg mucho mayor|≺ \\prec precede preferencia
≻ \\succ sucede preferencia|⪯ \\preceq preferencia débil|⪰ \\succeq preferencia débil|∈ \\in pertenece|∉ \\notin no pertenece|∋ \\ni contiene
⊂ \\subset subconjunto|⊃ \\supset|⊆ \\subseteq subconjunto|⊇ \\supseteq|⊄ \\not\\subset|⊏ \\sqsubset|⊥ \\perp perpendicular independiente
∥ \\parallel paralelo|∣ \\mid tal que dado|⊢ \\vdash deduce|⊨ \\models modela|≐ \\doteq|≜ \\triangleq definido como|≔ \\coloneqq definido como
≲ \\lesssim|≳ \\gtrsim|⋈ \\bowtie|≍ \\asymp""",
    "Flechas": """
→ \\to tiende a flecha derecha|← \\leftarrow flecha izquierda|↔ \\leftrightarrow|⇒ \\Rightarrow implica|⇐ \\Leftarrow|⇔ \\Leftrightarrow si y solo si
⟹ \\implies implica|⟺ \\iff si y solo si|↦ \\mapsto asigna|⟶ \\longrightarrow|⟵ \\longleftarrow|⟼ \\longmapsto|↑ \\uparrow sube|↓ \\downarrow baja
↕ \\updownarrow|⇑ \\Uparrow|⇓ \\Downarrow|↗ \\nearrow creciente|↘ \\searrow decreciente|↙ \\swarrow|↖ \\nwarrow|↪ \\hookrightarrow inyección
↩ \\hookleftarrow|⇀ \\rightharpoonup converge débilmente|⇌ \\rightleftharpoons equilibrio|⇝ \\leadsto|↠ \\twoheadrightarrow sobreyección
x→ \\xrightarrow{%|} flecha con texto""",
    "Lógica y conjuntos": """
∀ \\forall para todo|∃ \\exists existe|∄ \\nexists no existe|¬ \\neg negación|∅ \\emptyset vacío|∅ \\varnothing vacío|∞ \\infty infinito
∴ \\therefore por lo tanto|∵ \\because porque|⊤ \\top verdadero|⊥ \\bot falso|ℵ \\aleph|∎ \\qed fin de la demostración|□ \\square cuadrado
◊ \\Diamond|∠ \\angle ángulo|△ \\triangle triángulo|… \\ldots puntos|⋯ \\cdots puntos|⋮ \\vdots puntos|⋱ \\ddots puntos|′ \\prime prima
° ^{\\circ} grado|ℓ \\ell|ℏ \\hbar|ℜ \\Re parte real|ℑ \\Im parte imaginaria|ı \\imath|ȷ \\jmath""",
    "Letras": """
ℝ \\mathbb{R} reales|ℕ \\mathbb{N} naturales|ℤ \\mathbb{Z} enteros|ℚ \\mathbb{Q} racionales|ℂ \\mathbb{C} complejos|𝔼 \\mathbb{E} esperanza
ℙ \\mathbb{P} probabilidad|𝟙 \\mathbb{1} indicadora|ℒ \\mathcal{L} lagrangiano verosimilitud|𝒩 \\mathcal{N} normal|ℱ \\mathcal{F} filtración
ℋ \\mathcal{H} hamiltoniano|𝒪 \\mathcal{O} orden|𝒰 \\mathcal{U} uniforme|𝐱 \\mathbf{%|} negrita vector|𝒜 \\mathcal{%|} caligráfica
𝔸 \\mathbb{%|} pizarra|𝔞 \\mathfrak{%|} gótica|T \\top transpuesta|x \\text{%|} texto en la fórmula|x \\mathrm{%|} recta""",
    "Acentos": """
x̂ \\hat{%|} estimador gorro|x̂y \\widehat{%|} gorro ancho|x̄ \\bar{%|} media barra|x̅y \\overline{%|} barra ancha|x̃ \\tilde{%|} tilde
x̃y \\widetilde{%|} tilde ancha|x⃗ \\vec{%|} vector flecha|ẋ \\dot{%|} derivada temporal punto|ẍ \\ddot{%|} segunda derivada|x̲ \\underline{%|} subrayado
x̆ \\breve{%|}|x̌ \\check{%|}|x́ \\acute{%|}|x̀ \\grave{%|}|x⃰ %|^{*} óptimo asterisco|⏞ \\overbrace{%|}^{} llave arriba|⏟ \\underbrace{%|}_{} llave abajo""",
    "Funciones": """
log \\log logaritmo|ln \\ln logaritmo natural|exp \\exp exponencial|lím \\lim_{%|} límite|máx \\max_{%|} máximo|mín \\min_{%|} mínimo
argmáx \\operatorname*{arg\\,max}_{%|} argumento máximo|argmín \\operatorname*{arg\\,min}_{%|} argumento mínimo|sup \\sup supremo|ínf \\inf ínfimo
sen \\sin seno|cos \\cos coseno|tan \\tan tangente|sinh \\sinh|cosh \\cosh|tanh \\tanh|arcsen \\arcsin|arccos \\arccos|arctan \\arctan
det \\det determinante|dim \\dim dimensión|ker \\ker núcleo|Pr \\Pr probabilidad|gcd \\gcd máximo común divisor
Var \\operatorname{Var} varianza|Cov \\operatorname{Cov} covarianza|plím \\operatorname{plim} límite en probabilidad""",
    "Delimitadores": """
(x) \\left( %| \\right) ~paréntesis|[x] \\left[ %| \\right] ~corchetes|{x} \\left\\{ %| \\right\\} ~llaves|⟨x⟩ \\langle %| \\rangle ~ángulos producto interno
∣x∣ \\lvert %| \\rvert ~valor absoluto|‖x‖ \\lVert %| \\rVert ~norma|⌊x⌋ \\lfloor %| \\rfloor ~piso|⌈x⌉ \\lceil %| \\rceil ~techo|x∣ \\left. %| \\right|_{} ~evaluado en""",
    "Construcciones": """
a⁄b \\frac{%|}{} fracción|a⁄b \\dfrac{%|}{} fracción grande|ⁿ√ \\sqrt[]{%|} raíz enésima|xⁿ ^{%|} superíndice potencia|xₙ _{%|} subíndice
(ⁿₖ) \\binom{%|}{} combinatoria binomial|∂f \\frac{\\partial %|}{\\partial } ~derivada parcial|df \\frac{d %|}{d } ~derivada
∑ \\sum_{%|}^{} suma con límites|∏ \\prod_{%|}^{} producto con límites|∫ \\int_{%|}^{} \\,dx ~integral con límites|≝ \\stackrel{%|}{=} encima del igual
→ᵈ \\xrightarrow{d} converge en distribución|→ᵖ \\xrightarrow{p} converge en probabilidad""",
}
MAX_USADOS = 32


def _plano(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.casefold()) if not unicodedata.combining(c))


def _leer(categoria: str, datos: str) -> list[dict]:
    """Separa por «|» solo donde empieza otro símbolo (su glifo y una orden: `\\`, `^`, `_` o `%`): no parte el `%|` del
    cursor ni `\\right|`. El nombre va tras el primer espacio o, si la orden lleva espacios, tras «~»."""
    salida = []
    for linea in datos.strip().splitlines():
        for trozo in re.split(r"(?<!%)\|(?=[^\s|]{1,7} [\\^_%])", linea):
            glifo, resto = trozo.split(" ", 1)
            orden, _, nombre = resto.partition("~") if "~" in resto else resto.partition(" ")
            salida.append({"glifo": glifo, "orden": orden.strip(), "nombre": nombre.strip(), "categoria": categoria,
                           "_busca": _plano(f"{orden} {nombre} {glifo}")})
    return salida


CATALOGO = [s for c, d in _DATOS.items() for s in _leer(c, d)]
CATEGORIAS = list(_DATOS)


def buscar(texto: str = "", categoria: str = "") -> list[dict]:
    """Los símbolos de una categoría y, si hay texto, los que contienen cada palabra (sin tildes: «union» halla «unión»)."""
    palabras = _plano(texto).split()
    return [s for s in CATALOGO if (not categoria or s["categoria"] == categoria) and all(p in s["_busca"] for p in palabras)]


class Simbolos(QObject):
    cambiado = Signal()                      # los favoritos o los usados

    def __init__(self, ajustes: QSettings | None = None, parent=None):
        super().__init__(parent)
        self._s = ajustes if ajustes is not None else QSettings()

    def _json(self, clave: str, defecto):
        try:
            v = json.loads(self._s.value(f"simbolos/{clave}", "") or "")
            return v if isinstance(v, type(defecto)) else defecto
        except (TypeError, ValueError):
            return defecto

    @Property("QVariantList", constant=True)
    def categorias(self) -> list:
        return CATEGORIAS

    @Slot(str, str, result="QVariantList")
    def buscar(self, texto: str, categoria: str) -> list:
        """`categoria`: una de `categorias`, «Favoritos», «Usados» o vacía (todas)."""
        if categoria in ("Favoritos", "Usados"):
            por_orden = {s["orden"]: s for s in reversed(CATALOGO)}
            if categoria == "Favoritos":
                ordenes = self._json("favoritos", [])
            else:
                usos = self._json("usados", {})
                ordenes = sorted(usos, key=lambda o: -usos[o])
            filas = [por_orden[o] for o in ordenes if o in por_orden]
            palabras = _plano(texto).split()
            filas = [s for s in filas if all(p in s["_busca"] for p in palabras)]
        else:
            filas = buscar(texto, categoria)
        return [{k: v for k, v in s.items() if k != "_busca"} for s in filas]

    @Slot(str)
    def anotarUso(self, orden: str) -> None:
        usos = self._json("usados", {})
        usos[orden] = int(usos.get(orden, 0)) + 1
        usos = dict(sorted(usos.items(), key=lambda p: -p[1])[:MAX_USADOS])
        self._s.setValue("simbolos/usados", json.dumps(usos, ensure_ascii=False))
        self.cambiado.emit()

    @Slot(str)
    def alternarFavorito(self, orden: str) -> None:
        lista = self._json("favoritos", [])
        lista = [o for o in lista if o != orden] if orden in lista else lista + [orden]
        self._s.setValue("simbolos/favoritos", json.dumps(lista, ensure_ascii=False))
        self.cambiado.emit()

    @Slot(str, result=bool)
    def esFavorito(self, orden: str) -> bool:
        return orden in self._json("favoritos", [])
