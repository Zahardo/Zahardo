"""Cartão de stack: índice editorial das áreas + teclado de tecnologias.

À esquerda, só tipografia: uma frase e um índice numerado. À direita, cada
ferramenta é uma "tecla" usinada com o logo oficial em branco; uma luz
percorre as teclas em sequência e acende cada logo na cor da marca.
"""

from __future__ import annotations

from logos import LOGOS
from theme import (EASE_OUT, EMERALD, FAINT, MUTED, TEXT, TEXT_SOFT, bezel,
                   bezel_defs, delay, esc, eyebrow, svg_document, text_width)

W, H = 1200, 464
UID = "sk"
PAD = 44
SPLIT_X = 460           # divisória entre as colunas
GRID_X = SPLIT_X + 40   # início das teclas

HEADLINE = ("Do modelo ao robô,", "em produção.")
AREAS = ("IA & Machine Learning", "Automação (RPA)", "Sistemas", "Tecnologia para negócios")

# (rótulo do grupo, ferramentas). Uma ferramenta é um slug de LOGOS ou,
# sem logo público, (nome, iniciais) desenhado como monograma neutro.
GROUPS: tuple[tuple[str, tuple], ...] = (
    ("Linguagens", ("python", "typescript", "javascript")),
    ("IA & dados", ("pytorch", "tensorflow", "scikitlearn", "pandas")),
    ("Automação", ("uipath", ("Automation Anywhere", "AA"), ("Power Automate", "PA"))),
    ("Infra", ("docker", "nodedotjs", "git")),
)

CAP_H = 58
CAP_GAP = 12
LOGO = 26
ROW_STEP = 100
WAVE_S = 8.0            # ciclo da luz que percorre as teclas
WAVE_STEP_S = 0.42      # atraso entre uma tecla e a próxima


def _lift(hex_color: str) -> str:
    """Clareia cores de marca muito escuras para não sumirem no fundo preto."""
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    luminance = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
    if luminance >= 0.3:
        return hex_color
    mix = 0.55
    return "#{:02X}{:02X}{:02X}".format(*(round(c + (255 - c) * mix) for c in (r, g, b)))


def _glyph(tool: object, x: float, y: float, color: str, extra: str = "") -> str:
    """Logo (ou monograma) de 22px com canto superior esquerdo em (x, y)."""
    scale = LOGO / 24
    if isinstance(tool, str):
        path = LOGOS[tool][2]
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({scale:.4f})" {extra}>'
                f'<path d="{path}" fill="{color}"/></g>')
    _, initials = tool
    return (
        f'<g {extra}><rect x="{x + .75:.1f}" y="{y + .75:.1f}" width="{LOGO - 1.5}" height="{LOGO - 1.5}" '
        f'rx="5.5" stroke="{color}" stroke-width="1.3"/>'
        f'<text x="{x + LOGO / 2:.1f}" y="{y + 17:.1f}" text-anchor="middle" class="m" font-size="10" '
        f'font-weight="700" letter-spacing=".3" fill="{color}">{esc(initials)}</text></g>'
    )


def _tool_meta(tool: object) -> tuple[str, str]:
    if isinstance(tool, str):
        name, color, _ = LOGOS[tool]
        return name, _lift(color)
    return tool[0], EMERALD


def _cap(tool: object, x: float, y: float, order: int, entry_ms: int) -> tuple[str, float]:
    name, brand = _tool_meta(tool)
    width = 14 + LOGO + 10 + text_width(name, 15) + 18
    lx, ly = x + 14, y + (CAP_H - LOGO) / 2
    wave = f'style="animation-delay:{order * WAVE_STEP_S:.2f}s"'
    svg = f"""
<g class="up" {delay(entry_ms)}>
  <rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{width - 1:.1f}" height="{CAP_H - 1}" rx="16" fill="#fff" fill-opacity=".03" stroke="#fff" stroke-opacity=".08"/>
  <rect x="{x + 3.5:.1f}" y="{y + 3.5:.1f}" width="{width - 7:.1f}" height="{CAP_H - 7}" rx="12.5" fill="url(#{UID}-cap)"/>
  <rect x="{x + 4:.1f}" y="{y + 4:.1f}" width="{width - 8:.1f}" height="{CAP_H - 8}" rx="12" stroke="url(#{UID}-caprim)"/>
  <circle cx="{lx + LOGO / 2:.1f}" cy="{ly + LOGO / 2:.1f}" r="22" fill="{brand}" class="lit glow" {wave}/>
  {_glyph(tool, lx, ly, "#E9E9EF", 'opacity=".92"')}
  {_glyph(tool, lx, ly, brand, f'class="lit" {wave}')}
  <text x="{lx + LOGO + 10:.1f}" y="{y + CAP_H / 2 + 5.3:.1f}" class="d" font-size="15" font-weight="500" fill="{TEXT_SOFT}">{esc(name)}</text>
</g>"""
    return svg, width


def _keyboard() -> str:
    parts = []
    order = 0
    y = 50
    for g, (label, tools) in enumerate(GROUPS):
        parts.append(
            f'<text x="{GRID_X}" y="{y}" class="m up" {delay(200 + g * 90)} font-size="10.5" '
            f'letter-spacing="1.6" fill="{FAINT}">{esc(label.upper())}</text>'
        )
        x = GRID_X
        for tool in tools:
            svg, width = _cap(tool, x, y + 12, order, int(260 + g * 90 + (x - GRID_X) / 6))
            parts.append(svg)
            x += width + CAP_GAP
            order += 1
        y += ROW_STEP
    return "".join(parts)


def _editorial() -> str:
    parts = [eyebrow(PAD, 44, "Stack & atuação", dot=EMERALD)]
    for n, line in enumerate(HEADLINE):
        parts.append(
            f'<text x="{PAD - 2}" y="{124 + n * 40}" class="d up" {delay(100 + n * 80)} font-size="32" '
            f'font-weight="600" letter-spacing="-1" fill="{TEXT if n == 0 else MUTED}">{esc(line)}</text>'
        )
    top = 262
    for n, area in enumerate(AREAS):
        y = top + n * 50
        parts.append(
            f'<g class="up" {delay(320 + n * 80)}>'
            f'<path d="M{PAD} {y - 28}H{SPLIT_X - 40}" stroke="#fff" stroke-opacity=".07"/>'
            f'<text x="{PAD}" y="{y}" class="m" font-size="11" letter-spacing="1" fill="{EMERALD}" fill-opacity=".8">{n + 1:02d}</text>'
            f'<text x="{PAD + 40}" y="{y}" class="d" font-size="17.5" font-weight="500" letter-spacing="-.2" fill="{TEXT}">{esc(area)}</text>'
            f"</g>"
        )
    return "".join(parts)


def render(_stats: dict | None = None) -> str:
    on = 0.9 / WAVE_S * 100      # % do ciclo para acender
    off = 2.4 / WAVE_S * 100     # % do ciclo para apagar
    css = (
        f"@keyframes lit{{0%,{off:.1f}%,100%{{opacity:0}}{on:.1f}%{{opacity:1}}}}"
        f".lit{{opacity:0;animation:lit {WAVE_S}s {EASE_OUT} infinite}}"
        ".glow{filter:url(#sk-blur);fill-opacity:.35}"
    )
    defs = f"""<defs>{bezel_defs(UID, W, H)}
<linearGradient id="{UID}-cap" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17171D"/><stop offset="1" stop-color="#0E0E12"/></linearGradient>
<linearGradient id="{UID}-caprim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".45" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<filter id="{UID}-blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter></defs>"""
    body = f"""{defs}{bezel(UID, 0, 0, W, H)}
{_editorial()}
<path d="M{SPLIT_X} 44V{H - 44}" stroke="#fff" stroke-opacity=".07"/>
{_keyboard()}"""
    return svg_document(W, H, body, css=css, title="Stack e áreas de atuação")
