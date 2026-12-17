"""Métricas derivadas de data/stats.json, usadas pelos cartões e pelo 3D."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

WEEKS = 53
MONTHS_PT = ("jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez")


@dataclass(frozen=True)
class Day:
    when: date
    week: int      # 0..52, da mais antiga (esquerda) para a atual
    weekday: int   # 0 = domingo, como no calendário do GitHub
    count: int


@dataclass(frozen=True)
class Metrics:
    days: tuple[Day, ...]
    total: int
    longest_streak: int
    current_streak: int
    busiest: Day | None
    weekly_avg: float
    active_days: int


def calendar_days(stats: dict) -> tuple[Day, ...]:
    """53 semanas terminando hoje e começando num domingo (layout do GitHub)."""
    until = date.fromisoformat(stats["until"])
    daily = stats.get("daily", {})
    last_sunday = until - timedelta(days=(until.weekday() + 1) % 7)
    start = last_sunday - timedelta(weeks=WEEKS - 1)
    days = []
    current = start
    while current <= until:
        offset = (current - start).days
        count = int(daily.get(current.isoformat(), 0))
        days.append(Day(current, offset // 7, offset % 7, count))
        current += timedelta(days=1)
    return tuple(days)


def _streaks(days: tuple[Day, ...]) -> tuple[int, int]:
    longest = run = 0
    for day in days:
        run = run + 1 if day.count else 0
        longest = max(longest, run)
    # hoje sem commit ainda não quebra a sequência atual
    tail = days[:-1] if days and not days[-1].count else days
    current = 0
    for day in reversed(tail):
        if not day.count:
            break
        current += 1
    return longest, current


def compute(stats: dict) -> Metrics:
    days = calendar_days(stats)
    total = sum(d.count for d in days)
    longest, current = _streaks(days)
    busiest = max(days, key=lambda d: d.count) if total else None
    return Metrics(
        days=days,
        total=total,
        longest_streak=longest,
        current_streak=current,
        busiest=busiest,
        weekly_avg=total / WEEKS,
        active_days=sum(1 for d in days if d.count),
    )


def short_date(when: date) -> str:
    return f"{when.day} {MONTHS_PT[when.month - 1]}"
