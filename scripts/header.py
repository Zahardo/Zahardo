"""Header animado: nome, proposta e uma constelação neural viva."""

from __future__ import annotations

import math

from theme import (CYAN, EASE_DRIFT, EASE_OUT, EMERALD, FAINT, MUTED, TEXT_SOFT,
                   VIOLET, VIOLET_SOFT, bezel, bezel_defs, delay, esc, eyebrow,
                   grain, svg_document)

W, H = 1200, 400
UID = "hd"
LEFT = 64

NAME = "Paulo Cavalheiro"
EYEBROW = "Engenharia da Computação · IA & Automação"
PITCH = (
    "Crio soluções inteligentes com IA, automação",
    "e sistemas que geram impacto real nos negócios.",
)
META = ("Capivari de Baixo, SC", "Pós-graduação em IA & Negócios", "Pantheon Sistemas")

# Constelação (lado direito)
CX, CY = 985, 200
RINGS = ((0, 1), (58, 5), (112, 8), (158, 9))  # (raio, nós)


def _orbs() -> tuple[str, str, str]:
    orbs = (
        ("violet", VIOLET, 930, 60, 330, 0.55, 19),
        ("emerald", EMERALD, 1110, 400, 250, 0.32, 23),
        ("cyan", CYAN, 560, -60, 230, 0.16, 27),
    )
    defs, shapes = [], []
    for name, color, x, y, r, alpha, secs in orbs:
        defs.append(
            f'<radialGradient id="{UID}-{name}"><stop offset="0" stop-color="{color}" '
            f'stop-opacity="{alpha}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/>'
            f"</radialGradient>"
        )
        shapes.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{UID}-{name})" '
            f'style="animation:drift-{name} {secs}s {EASE_DRIFT} infinite alternate"/>'
        )
    css = (
        "@keyframes drift-violet{to{transform:translate(-46px,34px)}}"
        "@keyframes drift-emerald{to{transform:translate(-60px,-28px)}}"
        "@keyframes drift-cyan{to{transform:translate(70px,26px)}}"
    )
    return "".join(defs), "".join(shapes), css


def _grid() -> tuple[str, str]:
    """Grade de linhas finíssimas que se dissolve em direção ao texto."""
    defs = f"""
<radialGradient id="{UID}-gridfade" cx="{CX}" cy="{CY}" r="520" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#fff" stop-opacity="1"/>
  <stop offset="1" stop-color="#fff" stop-opacity="0"/>
</radialGradient>
<mask id="{UID}-gridmask"><rect width="{W}" height="{H}" fill="url(#{UID}-gridfade)"/></mask>"""
    step = 40
    lines = [f'<path d="M{x} 0V{H}"/>' for x in range(step, W, step)]
    lines += [f'<path d="M0 {y}H{W}"/>' for y in range(step, H, step)]
    shape = (
        f'<g mask="url(#{UID}-gridmask)" stroke="#fff" stroke-opacity=".045" '
        f'class="fade" {delay(200)}>{"".join(lines)}</g>'
    )
    return defs, shape


def _nodes() -> list[tuple[float, float, int]]:
    nodes = []
    for ring, (radius, count) in enumerate(RINGS):
        offset = ring * 0.9
        for i in range(count):
            angle = offset + i * 2 * math.pi / count
            wobble = 1 + 0.08 * math.sin(i * 2.3 + ring)
            nodes.append((CX + radius * wobble * math.cos(angle),
                          CY + radius * wobble * math.sin(angle) * 0.86, ring))
    return nodes


def _edges(nodes: list[tuple[float, float, int]]) -> list[tuple[int, int]]:
    """Cada nó liga aos dois vizinhos mais próximos no mesmo anel ou no anel interno."""
    edges: set[tuple[int, int]] = set()
    for i, (x, y, ring) in enumerate(nodes):
        candidates = [
            (math.dist((x, y), (ox, oy)), j)
            for j, (ox, oy, oring) in enumerate(nodes)
            if j != i and oring in (ring, ring - 1)
        ]
        for _, j in sorted(candidates)[:2]:
            edges.add((min(i, j), max(i, j)))
    return sorted(edges)


def _constellation() -> tuple[str, str, str]:
    nodes = _nodes()
    edges = _edges(nodes)
    defs = f"""
<radialGradient id="{UID}-core"><stop offset="0" stop-color="{EMERALD}" stop-opacity=".9"/>
<stop offset=".35" stop-color="{EMERALD}" stop-opacity=".25"/><stop offset="1" stop-color="{EMERALD}" stop-opacity="0"/></radialGradient>
<linearGradient id="{UID}-pulse" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="{VIOLET_SOFT}"/><stop offset="1" stop-color="{EMERALD}"/></linearGradient>"""

    parts = [f'<g class="fade" {delay(500)}>']
    # órbitas tracejadas que deslizam devagar
    for k, (rx, ry, rot, secs) in enumerate(((176, 72, -18, 60), (128, 118, 24, 44))):
        parts.append(
            f'<ellipse cx="{CX}" cy="{CY}" rx="{rx}" ry="{ry}" transform="rotate({rot} {CX} {CY})" '
            f'stroke="#fff" stroke-opacity=".09" stroke-dasharray="2 7" '
            f'style="animation:orbit{k} {secs}s {EASE_DRIFT} infinite alternate"/>'
        )
    for i, j in edges:
        (x1, y1, _), (x2, y2, _) = nodes[i], nodes[j]
        parts.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="#fff" stroke-opacity=".11"/>')
    # sinais percorrendo algumas arestas
    for n, (i, j) in enumerate(edges[::3]):
        (x1, y1, _), (x2, y2, _) = nodes[i], nodes[j]
        length = math.dist((x1, y1), (x2, y2))
        parts.append(
            f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="url(#{UID}-pulse)" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-dasharray="10 {length + 40:.0f}" '
            f'stroke-dashoffset="{length + 10:.0f}" '
            f'style="animation:signal 3.6s {EASE_OUT} {n * 410}ms infinite"/>'
        )
    parts.append(f'<circle cx="{CX}" cy="{CY}" r="64" fill="url(#{UID}-core)" class="breathe"/>')
    for n, (x, y, ring) in enumerate(nodes):
        color = EMERALD if ring == 0 else (VIOLET_SOFT if n % 3 == 0 else "#E7E7EE")
        r = 4.2 if ring == 0 else 2.6 - ring * 0.35
        parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" '
            f'style="animation:pulse {2.4 + (n % 5) * 0.55:.2f}s {EASE_DRIFT} {n * 170}ms infinite"/>'
        )
    parts.append("</g>")
    css = (
        "@keyframes signal{to{stroke-dashoffset:-40}}"
        "@keyframes breathe{to{transform:scale(1.18);opacity:.65}}"
        "@keyframes orbit0{to{stroke-dashoffset:-90}}"
        "@keyframes orbit1{to{stroke-dashoffset:70}}"
        f".breathe{{transform-origin:{CX}px {CY}px;"
        f"animation:breathe 5s {EASE_DRIFT} infinite alternate}}"
    )
    return defs, "".join(parts), css


def _sweep() -> tuple[str, str, str]:
    """Reflexo que corre pela aresta superior, como luz passando no vidro."""
    defs = f"""
<linearGradient id="{UID}-sweep" x1="0" y1="0" x2="1" y2="0">
<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/>
<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>"""
    shape = (f'<rect x="-240" y="8" width="240" height="1" fill="url(#{UID}-sweep)" '
             f'style="animation:sweep 9s {EASE_OUT} 1.2s infinite"/>')
    css = "@keyframes sweep{0%{transform:translateX(0)}55%,100%{transform:translateX(1680px)}}"
    return defs, shape, css


def _copy() -> str:
    lines = [eyebrow(LEFT, 58, EYEBROW, ms=0)]
    lines.append(
        f'<text x="{LEFT - 3}" y="172" class="d up" {delay(120)} font-size="76" '
        f'font-weight="600" letter-spacing="-2.6" fill="url(#{UID}-name)">{esc(NAME)}</text>'
    )
    for n, line in enumerate(PITCH):
        lines.append(
            f'<text x="{LEFT}" y="{224 + n * 31}" class="d up" {delay(260 + n * 80)} '
            f'font-size="21" letter-spacing="-.2" fill="{TEXT_SOFT}">{esc(line)}</text>'
        )
    x = LEFT
    meta = [f'<g class="up" {delay(480)}>']
    for n, item in enumerate(META):
        if n:
            meta.append(f'<circle cx="{x + 12:.1f}" cy="331" r="1.6" fill="{FAINT}"/>')
            x += 24
        meta.append(f'<text x="{x:.1f}" y="335" class="m" font-size="12.5" fill="{MUTED}">{esc(item)}</text>')
        x += len(item) * 12.5 * 0.61
    meta.append("</g>")
    return "".join(lines) + "".join(meta)


def render(_stats: dict | None = None) -> str:
    orb_defs, orb_shapes, orb_css = _orbs()
    grid_defs, grid_shape = _grid()
    con_defs, con_shape, con_css = _constellation()
    sweep_defs, sweep_shape, sweep_css = _sweep()
    grain_defs, grain_use = grain(UID, 0.06)

    defs = f"""<defs>{bezel_defs(UID, W, H)}{orb_defs}{grid_defs}{con_defs}{sweep_defs}{grain_defs}
<linearGradient id="{UID}-name" x1="{LEFT}" y1="0" x2="{LEFT + 700}" y2="0" gradientUnits="userSpaceOnUse">
<stop offset="0" stop-color="#FFFFFF"/><stop offset=".7" stop-color="#E4E4EC"/><stop offset="1" stop-color="#A9A9B8"/></linearGradient>
<clipPath id="{UID}-clip"><rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="24"/></clipPath></defs>"""

    body = f"""{defs}{bezel(UID, 0, 0, W, H, radius=32, pad=8, core="#07070A")}
<g clip-path="url(#{UID}-clip)">{orb_shapes}{grid_shape}{con_shape}{grain_use}{sweep_shape}</g>
{_copy()}"""
    return svg_document(W, H, body, css=orb_css + con_css + sweep_css,
                        title=f"{NAME} — Engenharia da Computação, IA & Automação")
