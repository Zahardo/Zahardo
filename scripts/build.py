"""Gera todos os SVGs do perfil a partir de data/stats.json.

Uso:  python scripts/build.py
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

import cards
import contrib3d
import header
import stack

ROOT = Path(__file__).resolve().parent.parent
STATS = ROOT / "data" / "stats.json"
ASSETS = ROOT / "assets"

BUTTONS = {
    "btn-linkedin.svg": "LinkedIn",
    "btn-site.svg": "Pantheon Sistemas",
    "btn-email.svg": "Enviar e-mail",
}

log = logging.getLogger("build")


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not STATS.exists():
        log.error("%s não existe: rode scripts/collect.py antes.", STATS)
        return 1
    stats = json.loads(STATS.read_text(encoding="utf-8"))

    outputs = {
        "header.svg": header.render(stats),
        "atividade.svg": contrib3d.render(stats),
        "numeros.svg": cards.render_bento(stats),
        "stack.svg": stack.render(stats),
        **{name: cards.render_button(label) for name, label in BUTTONS.items()},
    }
    ASSETS.mkdir(exist_ok=True)
    for name, svg in outputs.items():
        (ASSETS / name).write_text(svg, encoding="utf-8")
        log.info("%-18s %6.1f KB", name, len(svg.encode()) / 1024)
    return 0


if __name__ == "__main__":
    sys.exit(main())
