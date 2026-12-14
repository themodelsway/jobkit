"""The names and tables `readiness` shows: one row per topic, and the sessions still open."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Final

# internal evidence label -> the name shown, weakest first
SHOWN: Final[dict[str, str]] = {
    "untested": "Not tried",
    "some gaps": "Some gaps",
    "aging": "Due for review",
    "solid-unlogged": "Self-rated",
    "solid-once": "Solid",
    "solid-repeated": "Solid",
}
MAX_TOPIC: Final[int] = 64


@dataclass(frozen=True)
class Row:
    """One topic: its name, evidence label, sessions practiced and the day last practiced (YYYY-MM-DD)."""

    topic: str
    label: str
    sessions: int
    last: str | None


def shown(label: str) -> str:
    """The name shown for an evidence label; story labels are shown as they are."""
    return SHOWN.get(label, label)


def day(value: str | None) -> str:
    """A stored date or time as in `Dec 13, 2026`; `-` when there is none."""
    if not value:
        return "-"
    when = date.fromisoformat(value[:10])
    return f"{when:%b} {when.day}, {when.year}"


def clipped(text: str) -> str:
    """A topic name that fits its column."""
    return text if len(text) <= MAX_TOPIC else text[:MAX_TOPIC - 3].rstrip() + "..."


def columns(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    """Aligned columns under a header, indented like the rest of the report."""
    widths = [max(len(r[i]) for r in (header, *rows)) for i in range(len(header))]
    return "\n".join("  " + "   ".join(cell.ljust(width) for cell, width in zip(r, widths, strict=True)).rstrip()
                     for r in (header, *rows))


def topics(rows: Sequence[Row]) -> str:
    """The topic table, weakest result first, then by name."""
    order = list(SHOWN)
    ranked = sorted(rows, key=lambda r: (order.index(r.label), r.topic.lower()))
    cells = [(clipped(r.topic), shown(r.label), str(r.sessions), day(r.last)) for r in ranked]
    return columns(("Topic", "Latest result", "Sessions practiced", "Last practiced"), cells)


def not_tried(counts: Mapping[str, int]) -> str:
    """The items with no row: how many are not tried, per area."""
    width = max(len(area) for area in counts)
    lines = "\n".join(f"    {area:<{width}} {n:>3}" for area, n in sorted(counts.items()))
    return f"  Not tried, by area:\n{lines}"


def open_sessions(rows: Sequence[Mapping[str, object]]) -> str:
    """The open sessions (rows of `sessions list`, newest first)."""
    head = "SESSIONS IN PROGRESS"
    cells = [(str(r["title"]), f"{r['logged']} of {r['total']}", day(str(r["updated"])))
             for r in rows if r["status"] == "open"]
    if not cells:
        return f"{head}: none."
    return f"{head}\n" + columns(("Session", "Answered", "Last practiced"), cells)
