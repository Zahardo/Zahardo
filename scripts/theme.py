"""Tokens visuais e helpers de SVG compartilhados por todos os geradores.

Direção: "Ethereal Glass" — preto OLED, orbs de gradiente, cartões em
"double-bezel" (casca externa + núcleo interno) e movimento com curvas
de mola. Tudo aqui é desenhado em código; nenhum recurso externo é
carregado, porque o GitHub serve os SVGs como <img> (sem fontes web,
sem scripts).
"""

from __future__ import annotations

from html import escape

# ── Cor ───────────────────────────────────────────────────────────────
BG = "#050505"
CORE = "#0C0C10"
HAIRLINE = "rgba(255,255,255,0.08)"
HAIRLINE_STRONG = "rgba(255,255,255,0.14)"
TEXT = "#F4F4F6"
TEXT_SOFT = "#B9B9C3"
MUTED = "#7C7C88"
FAINT = "#4A4A55"

EMERALD = "#34D399"
VIOLET = "#8B5CF6"
VIOLET_SOFT = "#A78BFA"
CYAN = "#67E8F9"

# Paleta categórica (linguagens). OTHER é reservada para "Outras".
CATEGORICAL = ["#34D399", "#A78BFA", "#67E8F9", "#FBBF24", "#FB7185", "#60A5FA"]
OTHER = "#5B5B66"

# Rampa sequencial do gráfico 3D: a luminância sobe a cada nível.
RAMP = ["#17171D", "#2E2457", "#5B3FC4", "#8B7BF0", "#4FD1A5", "#B7F5DC"]

# ── Tipografia (pilhas de sistema; SVG em <img> não carrega fonte web) ─
DISPLAY = (
    "'Segoe UI Variable Display','SF Pro Display',-apple-system,"
    "BlinkMacSystemFont,'Segoe UI','Ubuntu','Noto Sans',sans-serif"
)
MONO = (
    "'JetBrains Mono','SF Mono','Cascadia Code','Cascadia Mono',"
    "ui-monospace,Menlo,Consolas,monospace"
)

# ── Movimento ─────────────────────────────────────────────────────────
EASE_OUT = "cubic-bezier(0.32,0.72,0,1)"        # entrada com "massa"
EASE_DRIFT = "cubic-bezier(0.45,0.05,0.25,1)"   # deriva lenta e contínua
ENTRY_MS = 900

BASE_CSS = f"""
.d{{font-family:{DISPLAY}}}
.m{{font-family:{MONO}}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}}}
@keyframes fade{{from{{opacity:0}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
@keyframes pulse{{0%,100%{{opacity:.3}}50%{{opacity:1}}}}
.up{{animation:up {ENTRY_MS}ms {EASE_OUT} backwards}}
.fade{{animation:fade 1400ms {EASE_OUT} backwards}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def esc(text: object) -> str:
    return escape(str(text), quote=True)


def fmt_int(value: int) -> str:
    """1234 -> '1.234' (separador de milhar brasileiro)."""
    return f"{value:,}".replace(",", ".")


def text_width(text: str, size: float, mono: bool = False) -> float:
    """Largura aproximada de um texto, para dimensionar pílulas e chips."""
    if mono:
        return len(text) * size * 0.61
    wide = sum(1 for ch in text if ch in "MWmw@%")
    narrow = sum(1 for ch in text if ch in "iljtfr.,:;|!'· ")
    regular = len(text) - wide - narrow
    return size * (regular * 0.57 + wide * 0.84 + narrow * 0.3)


def delay(ms: int) -> str:
    return f'style="animation-delay:{ms}ms"'


def svg_document(width: int, height: int, body: str, css: str = "", title: str = "") -> str:
    title_tag = f"<title>{esc(title)}</title>" if title else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none" role="img">'
        f"{title_tag}<style>{BASE_CSS}{css}</style>{body}</svg>\n"
    )


def bezel_defs(uid: str, width: float, height: float) -> str:
    """Gradientes do 'double-bezel': aro iluminado no topo e brilho de borda."""
    return f"""
<linearGradient id="{uid}-rim" x1="0" y1="0" x2="0" y2="{height}" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#fff" stop-opacity=".18"/>
  <stop offset=".3" stop-color="#fff" stop-opacity=".05"/>
  <stop offset="1" stop-color="#fff" stop-opacity=".03"/>
</linearGradient>
<linearGradient id="{uid}-sheen" x1="0" y1="0" x2="{width}" y2="0" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/>
  <stop offset=".5" stop-color="#fff" stop-opacity=".28"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>"""


def bezel(uid: str, x: float, y: float, w: float, h: float,
          radius: float = 28, pad: float = 7, core: str = CORE) -> str:
    """Casca externa translúcida + núcleo interno com raio concêntrico."""
    inner_r = radius - pad
    return f"""
<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{radius}" fill="#fff" fill-opacity=".025" stroke="{HAIRLINE}"/>
<rect x="{x + pad}" y="{y + pad}" width="{w - 2 * pad}" height="{h - 2 * pad}" rx="{inner_r}" fill="{core}"/>
<rect x="{x + pad + .5}" y="{y + pad + .5}" width="{w - 2 * pad - 1}" height="{h - 2 * pad - 1}" rx="{inner_r - .5}" stroke="url(#{uid}-rim)"/>
<rect x="{x + radius}" y="{y + pad}" width="{w - 2 * radius}" height="1" fill="url(#{uid}-sheen)" opacity=".8"/>"""


def eyebrow(x: float, y: float, label: str, dot: str | None = EMERALD, ms: int = 0) -> str:
    """Pílula microscópica em caixa alta que antecede títulos."""
    size = 10.5
    tracking = 2.1
    label = label.upper()
    text_w = text_width(label, size, mono=True) + tracking * (len(label) - 1)
    dot_space = 15 if dot else 0
    width = text_w + 24 + dot_space
    dot_svg = ""
    if dot:
        dot_svg = (
            f'<circle cx="{x + 14}" cy="{y + 12}" r="5.5" fill="{dot}" opacity=".2" '
            f'style="animation:pulse 2.8s {EASE_DRIFT} infinite"/>'
            f'<circle cx="{x + 14}" cy="{y + 12}" r="2.4" fill="{dot}"/>'
        )
    return f"""
<g class="up" {delay(ms)}>
  <rect x="{x + .5}" y="{y + .5}" width="{width:.1f}" height="23" rx="11.5" fill="#fff" fill-opacity=".04" stroke="{HAIRLINE_STRONG}"/>
  {dot_svg}
  <text x="{x + 12 + dot_space}" y="{y + 15.6}" class="m" font-size="{size}" letter-spacing="{tracking}" fill="{TEXT_SOFT}">{esc(label)}</text>
</g>"""


def grain(uid: str, opacity: float = 0.05) -> tuple[str, str]:
    """Filtro de ruído tipo filme — devolve (defs, uso)."""
    defs = f"""
<filter id="{uid}-grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
  <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/>
</filter>"""
    use = f'<rect width="100%" height="100%" filter="url(#{uid}-grain)" opacity="{opacity}"/>'
    return defs, use
