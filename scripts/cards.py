"""Cartões do perfil: bento de números + linguagens, áreas de atuação, botões."""

from __future__ import annotations

from metrics import compute
from theme import (CATEGORICAL, EASE_OUT, EMERALD, FAINT, MUTED, OTHER, TEXT,
                   TEXT_SOFT, VIOLET, VIOLET_SOFT, bezel, bezel_defs, delay,
                   esc, eyebrow, fmt_int, svg_document, text_width)

GROW_CSS = (
    f".gx{{transform-box:fill-box;transform-origin:0 50%;animation:grow 1300ms {EASE_OUT} backwards}}"
    "@keyframes growy{from{transform:scaleY(0)}}"
    f".gy{{transform-box:fill-box;transform-origin:50% 100%;animation:growy 1100ms {EASE_OUT} backwards}}"
)


# ── Bento: números + linguagens ───────────────────────────────────────
BENTO_W, BENTO_H = 1200, 380
SPLIT = 724   # largura do cartão da esquerda
GUTTER = 16
TOP_LANGS = 6


def _metric(x: float, y: float, value: str, label: str, ms: int) -> str:
    return (
        f'<g class="up" {delay(ms)}>'
        f'<text x="{x}" y="{y}" class="d" font-size="42" font-weight="600" letter-spacing="-1.4" fill="{TEXT}">{esc(value)}</text>'
        f'<text x="{x + 1}" y="{y + 26}" class="m" font-size="10.5" letter-spacing="1.4" fill="{MUTED}">{esc(label.upper())}</text>'
        f"</g>"
    )


def _hours_chart(x: float, y: float, width: float, height: float,
                 hours: list[int]) -> tuple[str, str]:
    """Distribuição dos commits por hora do dia. Devolve (svg, legenda)."""
    peak = max(hours) if any(hours) else 0
    slot = width / 24
    bar_w = slot * 0.56
    parts = []
    for h, count in enumerate(hours):
        bh = max(3.0, count / peak * height) if peak else 3.0
        bx = x + h * slot + (slot - bar_w) / 2
        if not count:
            fill = "#26262F"
        elif count == peak:
            fill = "url(#bt-bar)"
        else:
            fill = "url(#bt-barsoft)"
        parts.append(
            f'<rect class="gy" {delay(500 + h * 35)} x="{bx:.1f}" y="{y + height - bh:.1f}" '
            f'width="{bar_w:.1f}" height="{bh:.1f}" rx="{min(4, bar_w / 2):.1f}" fill="{fill}"/>'
        )
    for h in (0, 6, 12, 18, 23):
        lx = x + h * slot + slot / 2
        parts.append(f'<text x="{lx:.1f}" y="{y + height + 20}" text-anchor="middle" class="m" '
                     f'font-size="10" fill="{FAINT}">{h:02d}h</text>')
    caption = f"pico às {hours.index(peak):02d}h" if peak else "sem dados"
    return "".join(parts), caption


def _languages(x: float, y: float, width: float, languages: dict[str, int]) -> str:
    total = sum(languages.values()) or 1
    ranked = sorted(languages.items(), key=lambda kv: kv[1], reverse=True)
    rows = [(name, value, CATEGORICAL[i]) for i, (name, value) in enumerate(ranked[:TOP_LANGS])]
    rest = sum(v for _, v in ranked[TOP_LANGS:])
    if rest:
        rows.append(("Outras", rest, OTHER))
    if not rows:
        return ""
    leader = rows[0][1]

    parts = [f'<clipPath id="bt-langclip"><rect x="{x}" y="{y}" width="{width}" height="10" rx="5"/></clipPath>',
             f'<g clip-path="url(#bt-langclip)"><g class="gx" {delay(300)}>']
    cursor = x
    for _, value, color in rows:
        seg = value / total * width
        parts.append(f'<rect x="{cursor:.1f}" y="{y}" width="{max(seg - 2, 1):.1f}" height="10" fill="{color}"/>')
        cursor += seg
    parts.append("</g></g>")

    track_x, track_w = x + 190, width - 260
    for n, (name, value, color) in enumerate(rows):
        ry = y + 52 + n * 31
        pct_txt = f"{value / total * 100:.1f}%".replace(".", ",")
        bar_w = max(2.0, track_w * value / leader)
        parts.append(
            f'<g class="up" {delay(420 + n * 70)}>'
            f'<circle cx="{x + 5}" cy="{ry - 5}" r="4" fill="{color}"/>'
            f'<text x="{x + 20}" y="{ry}" class="d" font-size="15.5" fill="{TEXT}">{esc(name)}</text>'
            f'<rect x="{track_x}" y="{ry - 7}" width="{track_w}" height="3" rx="1.5" fill="#fff" fill-opacity=".05"/>'
            f'<rect class="gx" {delay(600 + n * 70)} x="{track_x}" y="{ry - 7}" width="{bar_w:.1f}" '
            f'height="3" rx="1.5" fill="{color}" fill-opacity=".75"/>'
            f'<text x="{x + width}" y="{ry}" text-anchor="end" class="m" font-size="12.5" fill="{TEXT_SOFT}">{pct_txt}</text>'
            f"</g>"
        )
    return "".join(parts)


def render_bento(stats: dict) -> str:
    metrics = compute(stats)
    left_w = SPLIT
    right_x = SPLIT + GUTTER
    right_w = BENTO_W - right_x
    pad = 44

    numbers = (
        (fmt_int(stats.get("repos_total", 0)), "repositórios"),
        (fmt_int(stats.get("repos_active_30d", 0)), "ativos em 30 dias"),
        (f"{metrics.current_streak}d", "sequência atual"),
        (fmt_int(len(stats.get("primary_languages") or stats.get("languages", {}))), "linguagens"),
    )
    col = (left_w - 2 * pad) / 4
    metric_svg = "".join(
        _metric(pad + i * col, 138, value, label, 120 + i * 80)
        for i, (value, label) in enumerate(numbers)
    )
    dividers = "".join(
        f'<path d="M{pad + i * col - 18:.1f} 100V172" stroke="#fff" stroke-opacity=".06"/>'
        for i in (1, 2, 3)
    )
    hours_svg, caption = _hours_chart(pad, 232, left_w - 2 * pad, 82, stats.get("hours", [0] * 24))

    defs = f"""<defs>{bezel_defs("bt", BENTO_W, BENTO_H)}
<linearGradient id="bt-bar" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{EMERALD}"/></linearGradient>
<linearGradient id="bt-barsoft" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET_SOFT}" stop-opacity=".75"/></linearGradient>
<radialGradient id="bt-glow" cx="{BENTO_W - 60}" cy="20" r="380" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="{EMERALD}" stop-opacity=".12"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></radialGradient>
<clipPath id="bt-rclip"><rect x="{right_x + 7}" y="7" width="{right_w - 14}" height="{BENTO_H - 14}" rx="21"/></clipPath></defs>"""

    body = f"""{defs}
{bezel("bt", 0, 0, left_w, BENTO_H)}
{eyebrow(pad, 44, "Em números", dot=VIOLET_SOFT)}
{dividers}{metric_svg}
<g class="up" {delay(420)}>
  <text x="{pad}" y="214" class="m" font-size="10.5" letter-spacing="1.4" fill="{MUTED}">QUANDO OS COMMITS ACONTECEM</text>
  <text x="{left_w - pad}" y="214" text-anchor="end" class="m" font-size="10.5" letter-spacing="1" fill="{EMERALD}">{esc(caption.upper())}</text>
</g>
{hours_svg}
{bezel("bt", right_x, 0, right_w, BENTO_H)}
<g clip-path="url(#bt-rclip)"><rect x="{right_x}" width="{right_w}" height="{BENTO_H}" fill="url(#bt-glow)"/></g>
{eyebrow(right_x + pad - 6, 44, "Linguagens", dot=None, ms=200)}
<text x="{BENTO_W - pad + 6}" y="60" text-anchor="end" class="m fade" {delay(300)} font-size="10" letter-spacing="1" fill="{FAINT}">PRINCIPAL DE CADA REPO</text>
{_languages(right_x + pad - 6, 98, right_w - 2 * pad + 12, stats.get("primary_languages") or stats.get("languages", {}))}"""
    return svg_document(BENTO_W, BENTO_H, body, css=GROW_CSS, title="Números e linguagens")


# ── Áreas de atuação + ferramentas ────────────────────────────────────
STACK_W, STACK_H = 1200, 372

AREAS = (
    ("ia", "IA & Machine Learning", ("Modelos e IA aplicada a", "problemas reais de negócio.")),
    ("rpa", "Automação (RPA)", ("Robôs que assumem o", "trabalho repetitivo.")),
    ("sys", "Sistemas", ("Plataformas, APIs e", "integrações de ponta a ponta.")),
    ("biz", "Tecnologia p/ negócios", ("Soluções medidas pelo", "impacto que geram.")),
)

TOOLS = (
    ("Linguagens", ("Python", "TypeScript", "JavaScript")),
    ("IA & dados", ("PyTorch", "TensorFlow", "scikit-learn", "Pandas")),
    ("Automação", ("UiPath", "Automation Anywhere", "Power Automate")),
    ("Infra", ("Docker", "Node.js", "Git")),
)


def _icon(kind: str, cx: float, cy: float) -> str:
    """Ícones de traço ultrafino desenhados à mão (24×24, centrados)."""
    x, y = cx - 12, cy - 12
    paths = {
        "ia": (f'<circle cx="{x + 4}" cy="{y + 6}" r="2.2"/><circle cx="{x + 4}" cy="{y + 18}" r="2.2"/>'
               f'<circle cx="{x + 20}" cy="{y + 12}" r="2.2"/><circle cx="{x + 12}" cy="{y + 3}" r="1.6"/>'
               f'<circle cx="{x + 12}" cy="{y + 21}" r="1.6"/>'
               f'<path d="M{x + 6} {y + 7}L{x + 18} {y + 11.4}M{x + 6} {y + 17}L{x + 18} {y + 12.6}'
               f'M{x + 4} {y + 8.2}V{y + 15.8}M{x + 13.4} {y + 4}L{x + 19} {y + 10.2}'
               f'M{x + 13.4} {y + 20}L{x + 19} {y + 13.8}"/>'),
        "rpa": (f'<path d="M{x + 20} {y + 12}a8 8 0 0 1-13.7 5.6M{x + 4} {y + 12}a8 8 0 0 1 13.7-5.6"/>'
                f'<path d="M{x + 18} {y + 2.5}V{y + 6.8}H{x + 13.7}M{x + 6} {y + 21.5}V{y + 17.2}H{x + 10.3}"/>'
                f'<circle cx="{x + 12}" cy="{y + 12}" r="2"/>'),
        "sys": (f'<path d="M{x + 12} {y + 3}L{x + 21} {y + 7.5}L{x + 12} {y + 12}L{x + 3} {y + 7.5}Z"/>'
                f'<path d="M{x + 3} {y + 12}L{x + 12} {y + 16.5}L{x + 21} {y + 12}"/>'
                f'<path d="M{x + 3} {y + 16.5}L{x + 12} {y + 21}L{x + 21} {y + 16.5}"/>'),
        "biz": (f'<path d="M{x + 3} {y + 3}V{y + 21}H{x + 21}"/>'
                f'<path d="M{x + 6.5} {y + 16}L{x + 11} {y + 11}L{x + 14.5} {y + 14}L{x + 20} {y + 7}"/>'
                f'<path d="M{x + 16.5} {y + 7}H{x + 20}V{y + 10.5}"/>'),
    }
    return (f'<g stroke="{TEXT}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round" '
            f'fill="none">{paths[kind]}</g>')


def _area_tile(x: float, y: float, w: float, h: float, area: tuple, n: int) -> str:
    kind, title, desc = area
    ix, iy = x + 26, y + 30
    return f"""
<g class="up" {delay(150 + n * 90)}>
  <rect x="{x + .5:.1f}" y="{y + .5}" width="{w - 1:.1f}" height="{h - 1}" rx="18" fill="#fff" fill-opacity=".022" stroke="#fff" stroke-opacity=".06"/>
  <circle cx="{ix + 4:.1f}" cy="{iy + 4}" r="21" fill="#fff" fill-opacity=".035" stroke="#fff" stroke-opacity=".1"/>
  {_icon(kind, ix + 4, iy + 4)}
  <text x="{x + 22:.1f}" y="{y + 94}" class="d" font-size="18" font-weight="600" letter-spacing="-.3" fill="{TEXT}">{esc(title)}</text>
  <text x="{x + 22:.1f}" y="{y + 119}" class="d" font-size="14" fill="{MUTED}">{esc(desc[0])}</text>
  <text x="{x + 22:.1f}" y="{y + 139}" class="d" font-size="14" fill="{MUTED}">{esc(desc[1])}</text>
</g>"""


def _chip(x: float, y: float, label: str, ms: int) -> tuple[str, float]:
    width = text_width(label, 13) + 28
    svg = (
        f'<g class="up" {delay(ms)}><rect x="{x + .5:.1f}" y="{y + .5}" width="{width:.1f}" height="29" rx="14.5" '
        f'fill="#fff" fill-opacity=".04" stroke="#fff" stroke-opacity=".1"/>'
        f'<text x="{x + 14:.1f}" y="{y + 19.5}" class="d" font-size="13" fill="{TEXT_SOFT}">{esc(label)}</text></g>'
    )
    return svg, width


def render_stack(_stats: dict | None = None) -> str:
    pad = 44
    inner_w = STACK_W - 2 * pad
    gap = 14
    tile_w = (inner_w - 3 * gap) / 4
    tiles = "".join(
        _area_tile(pad + i * (tile_w + gap), 84, tile_w, 162, area, i)
        for i, area in enumerate(AREAS)
    )

    chips = []
    x, y = pad, 284
    ms = 500
    for group, tools in TOOLS:
        label_w = text_width(group.upper(), 10.5, mono=True) + 1.2 * len(group) + 12
        needed = label_w + sum(text_width(t, 13) + 36 for t in tools)
        if x > pad and x + needed > STACK_W - pad:
            x, y = pad, y + 42
        chips.append(f'<text x="{x:.1f}" y="{y + 19}" class="m up" {delay(ms)} font-size="10.5" '
                     f'letter-spacing="1.2" fill="{FAINT}">{esc(group.upper())}</text>')
        x += label_w
        for tool in tools:
            svg, width = _chip(x, y, tool, ms)
            chips.append(svg)
            x += width + 8
            ms += 35
        x += 22

    height = max(STACK_H, y + 29 + 44)
    body = f"""<defs>{bezel_defs("st", STACK_W, height)}</defs>
{bezel("st", 0, 0, STACK_W, height)}
{eyebrow(pad, 44, "O que eu construo", dot=EMERALD)}
{tiles}
<path d="M{pad} 266H{STACK_W - pad}" stroke="#fff" stroke-opacity=".06"/>
{"".join(chips)}"""
    return svg_document(STACK_W, height, body, title="Áreas de atuação e ferramentas")


# ── Botões de contato (pílula com ícone aninhado) ─────────────────────
def render_button(label: str) -> str:
    size = 15
    h = 56
    w = round(26 + text_width(label, size) + 18 + 36 + 10)
    cx, cy = w - 28, h / 2
    css = (
        "@keyframes nudge{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(2px,-2px)}}"
        f".nudge{{animation:nudge 4.5s {EASE_OUT} 1.5s infinite}}"
    )
    body = f"""<defs>{bezel_defs("bn", w, h)}
<linearGradient id="bn-fill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#17171D"/><stop offset="1" stop-color="#0E0E12"/></linearGradient></defs>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{h / 2 - .5}" fill="#fff" fill-opacity=".03" stroke="#fff" stroke-opacity=".1"/>
<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="{h / 2 - 5}" fill="url(#bn-fill)"/>
<rect x="5.5" y="5.5" width="{w - 11}" height="{h - 11}" rx="{h / 2 - 5.5}" stroke="url(#bn-rim)"/>
<text x="26" y="{cy + 5.2}" class="d" font-size="{size}" font-weight="500" fill="{TEXT}">{esc(label)}</text>
<circle cx="{cx}" cy="{cy}" r="15" fill="#fff" fill-opacity=".08"/>
<g class="nudge" stroke="{TEXT}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">
<path d="M{cx - 4} {cy + 4}L{cx + 4} {cy - 4}M{cx - 2.5} {cy - 4}H{cx + 4}V{cy + 2.5}"/></g>"""
    return svg_document(w, h, body, css=css, title=label)
