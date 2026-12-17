"""Calendário de commits em 3D: 53 semanas × 7 dias como uma cidade de barras.

Projeção axonométrica feita à mão: o eixo das semanas desce suave para a
direita, o eixo dos dias desce para a esquerda. Cada barra tem três faces
(topo, frente, lateral) com sombreamento fixo e sobe em onda na entrada.
"""

from __future__ import annotations

import math

from metrics import Day, Metrics, compute, short_date
from theme import (EASE_DRIFT, EASE_OUT, EMERALD, FAINT, MUTED, RAMP, TEXT,
                   TEXT_SOFT, VIOLET, bezel, bezel_defs, delay, esc, eyebrow,
                   fmt_int, svg_document)

W, H = 1200, 450
UID = "c3"

# eixos da projeção (px por semana / por dia)
AX, AY = 12.4, 3.6
BX, BY = 8.6, 6.2
GAP = 0.18          # fração da célula deixada livre entre barras
HMAX = 104          # altura da barra mais alta
OX, OY = 468, 162   # origem: canto (semana 0, domingo)

SHADE_FRONT = 0.62
SHADE_SIDE = 0.44


def _shade(hex_color: str, factor: float) -> str:
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#{:02X}{:02X}{:02X}".format(*(round(c * factor) for c in (r, g, b)))


def _pt(w: float, d: float, lift: float = 0.0) -> tuple[float, float]:
    return OX + w * AX - d * BX, OY + w * AY + d * BY - lift


def _poly(points: list[tuple[float, float]]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def _levels(days: tuple[Day, ...]) -> tuple[list[float], float]:
    """Limiares dos níveis 1..5 (quantis dos dias com commit) e o teto de altura."""
    counts = sorted(d.count for d in days if d.count)
    if not counts:
        return [1, 1, 1, 1], 1.0

    def q(p: float) -> float:
        return counts[min(len(counts) - 1, int(p * len(counts)))]

    return [q(.25), q(.5), q(.75), q(.92)], max(1.0, q(.97))


def _level(count: int, thresholds: list[float]) -> int:
    if not count:
        return 0
    return 1 + sum(1 for t in thresholds if count > t)


def _height(count: int, cap: float) -> float:
    if not count:
        return 0.0
    return 5 + (min(count, cap) / cap) ** 0.75 * (HMAX - 5)


def _bar(day: Day, thresholds: list[float], cap: float) -> str:
    level = _level(day.count, thresholds)
    w0, w1 = day.week + GAP / 2, day.week + 1 - GAP / 2
    d0, d1 = day.weekday + GAP / 2, day.weekday + 1 - GAP / 2
    h = _height(day.count, cap)
    top = _poly([_pt(w0, d0, h), _pt(w1, d0, h), _pt(w1, d1, h), _pt(w0, d1, h)])
    faces = [f'<polygon class="t{level}" points="{top}"/>']
    if h:
        front = _poly([_pt(w0, d1), _pt(w1, d1), _pt(w1, d1, h), _pt(w0, d1, h)])
        side = _poly([_pt(w1, d0), _pt(w1, d1), _pt(w1, d1, h), _pt(w1, d0, h)])
        faces += [f'<polygon class="f{level}" points="{front}"/>',
                  f'<polygon class="s{level}" points="{side}"/>']
    wave = day.week * 22 + day.weekday * 14
    return f'<g class="r" {delay(400 + wave)}>{"".join(faces)}</g>'


def _level_css() -> str:
    rules = []
    for level, color in enumerate(RAMP):
        rules.append(f".t{level}{{fill:{color}}}")
        rules.append(f".f{level}{{fill:{_shade(color, SHADE_FRONT)}}}")
        rules.append(f".s{level}{{fill:{_shade(color, SHADE_SIDE)}}}")
    return "".join(rules)


def _month_labels(metrics: Metrics) -> str:
    angle = math.degrees(math.atan2(AY, AX))
    labels = []
    seen: set[int] = set()
    for day in metrics.days:
        if day.weekday or day.when.day > 7 or day.when.month in seen:
            continue
        seen.add(day.when.month)
        x, y = _pt(day.week + 0.5, 7.9)
        month = short_date(day.when).split()[1].upper()
        labels.append(
            f'<text x="{x:.1f}" y="{y:.1f}" transform="rotate({angle:.1f} {x:.1f} {y:.1f})" '
            f'class="m" font-size="10.5" letter-spacing=".6" fill="{FAINT}">{esc(month)}</text>'
        )
    return f'<g class="fade" {delay(1500)}>{"".join(labels)}</g>'


def _floor() -> str:
    """Base do gráfico: o contorno do calendário inteiro, em vidro."""
    corners = [_pt(0, 0), _pt(53, 0), _pt(53, 7), _pt(0, 7)]
    pad = [_pt(-0.6, -0.6), _pt(53.6, -0.6), _pt(53.6, 7.6), _pt(-0.6, 7.6)]
    return (
        f'<polygon points="{_poly(pad)}" fill="#fff" fill-opacity=".018" stroke="#fff" '
        f'stroke-opacity=".07" class="fade" {delay(250)}/>'
        f'<polygon points="{_poly(corners)}" fill="none" stroke="#fff" stroke-opacity=".04"/>'
    )


def _peak_marker(metrics: Metrics, cap: float) -> str:
    peak = metrics.busiest
    if not peak:
        return ""
    x, y = _pt(peak.week + 0.5, peak.weekday + 0.5, _height(peak.count, cap))
    tip_y = max(46.0, y - 40)
    label = f"PICO · {peak.count} commits · {short_date(peak.when)}"
    width = len(label) * 10 * 0.61 + 22
    lx = min(x + 10, W - 40 - width)
    return f"""
<g class="fade" {delay(1900)}>
  <path d="M{x:.1f} {y - 4:.1f}V{tip_y + 11:.1f}" stroke="{EMERALD}" stroke-opacity=".6" stroke-dasharray="2 3"/>
  <circle cx="{x:.1f}" cy="{y - 2:.1f}" r="7" fill="{EMERALD}" opacity=".25" style="animation:pulse 2.6s {EASE_DRIFT} infinite"/>
  <circle cx="{x:.1f}" cy="{y - 2:.1f}" r="2.6" fill="{EMERALD}"/>
  <rect x="{lx:.1f}" y="{tip_y:.1f}" width="{width:.1f}" height="22" rx="11" fill="#0C0C10" stroke="{EMERALD}" stroke-opacity=".35"/>
  <text x="{lx + 11:.1f}" y="{tip_y + 14.8:.1f}" class="m" font-size="10" letter-spacing=".5" fill="{TEXT_SOFT}">{esc(label)}</text>
</g>"""


def _legend() -> str:
    x, y = 388, 410  # canto inferior esquerdo da área do gráfico, longe da borda frontal
    cells = "".join(
        f'<rect x="{x + 44 + i * 16}" y="{y - 9}" width="11" height="11" rx="3" fill="{c}"/>'
        for i, c in enumerate(RAMP)
    )
    end = x + 44 + len(RAMP) * 16 + 6
    return (
        f'<g class="fade" {delay(1600)}>'
        f'<text x="{x}" y="{y}" class="m" font-size="10.5" fill="{FAINT}">menos</text>{cells}'
        f'<text x="{end}" y="{y}" class="m" font-size="10.5" fill="{FAINT}">mais</text></g>'
    )


def _side_panel(metrics: Metrics, stats: dict) -> str:
    left = 56
    busiest = metrics.busiest
    rows = (
        ("maior sequência", f"{metrics.longest_streak} dias"),
        ("dias com commit", f"{metrics.active_days} de {len(metrics.days)}"),
        ("média semanal", f"{metrics.weekly_avg:.1f}".replace(".", ",")),
        ("dia mais intenso", f"{busiest.count} · {short_date(busiest.when)}" if busiest else "—"),
    )
    repos = stats.get("repos_with_commits", 0)
    parts = [
        eyebrow(left, 48, "Atividade · 12 meses", ms=0),
        f'<text x="{left - 3}" y="152" class="d up" {delay(120)} font-size="78" font-weight="600" '
        f'letter-spacing="-3" fill="{TEXT}">{fmt_int(metrics.total)}</text>',
        f'<text x="{left}" y="184" class="d up" {delay(200)} font-size="16" fill="{TEXT_SOFT}">'
        f"commits em {repos} repositórios,</text>",
        f'<text x="{left}" y="206" class="d up" {delay(240)} font-size="16" fill="{TEXT_SOFT}">'
        f"somando todas as branches</text>",
    ]
    for n, (label, value) in enumerate(rows):
        y = 262 + n * 42
        parts.append(
            f'<g class="up" {delay(340 + n * 70)}>'
            f'<path d="M{left} {y - 21}H{left + 250}" stroke="#fff" stroke-opacity=".06"/>'
            f'<text x="{left}" y="{y}" class="m" font-size="10.5" letter-spacing="1.4" fill="{MUTED}">{esc(label.upper())}</text>'
            f'<text x="{left + 250}" y="{y}" text-anchor="end" class="d" font-size="17" font-weight="500" fill="{TEXT}">{esc(value)}</text>'
            f"</g>"
        )
    return "".join(parts)


def render(stats: dict) -> str:
    metrics = compute(stats)
    thresholds, cap = _levels(metrics.days)
    # pintor: do fundo (topo da tela) para a frente
    bars = sorted(metrics.days, key=lambda d: (d.week * AY + d.weekday * BY, d.week))
    body_bars = "".join(_bar(d, thresholds, cap) for d in bars)

    defs = f"""<defs>{bezel_defs(UID, W, H)}
<radialGradient id="{UID}-glow" cx="800" cy="250" r="420" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="{VIOLET}" stop-opacity=".22"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
<radialGradient id="{UID}-glow2" cx="1080" cy="420" r="260" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="{EMERALD}" stop-opacity=".14"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></radialGradient>
<clipPath id="{UID}-clip"><rect x="7" y="7" width="{W - 14}" height="{H - 14}" rx="21"/></clipPath></defs>"""

    css = (
        "@keyframes rise{from{opacity:0;transform:translateY(26px)}}"
        f".r{{animation:rise 1100ms {EASE_OUT} backwards}}"
        "@keyframes haze{to{transform:translate(-40px,16px)}}"
        f".haze{{animation:haze 18s {EASE_DRIFT} infinite alternate}}"
        + _level_css()
    )
    body = f"""{defs}{bezel(UID, 0, 0, W, H)}
<g clip-path="url(#{UID}-clip)">
  <rect class="haze" x="300" y="0" width="1000" height="{H}" fill="url(#{UID}-glow)"/>
  <rect width="{W}" height="{H}" fill="url(#{UID}-glow2)"/>
</g>
{_side_panel(metrics, stats)}
<path d="M352 48V{H - 48}" stroke="#fff" stroke-opacity=".06"/>
{_floor()}{body_bars}{_month_labels(metrics)}{_peak_marker(metrics, cap)}{_legend()}"""
    return svg_document(W, H, body, css=css,
                        title=f"{fmt_int(metrics.total)} commits nos últimos 12 meses")
