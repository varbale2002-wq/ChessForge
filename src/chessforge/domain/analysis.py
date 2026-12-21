"""Result of an engine analysis and how to show the score."""

import math
from dataclasses import dataclass, field

import chess


@dataclass
class Analysis:
    """Engine result. The score is always from White's point of view."""

    fen: str
    cp: int | None = None  # centipawns, None if mate or unknown
    mate: int | None = None  # moves to mate; positive = White mates
    best_move: chess.Move | None = None
    pv_san: list[str] = field(default_factory=list)
    depth: int = 0


def format_score(cp: int | None, mate: int | None) -> str:
    """+0.35, -1.20, #3 (White mates in 3), -#2 (Black mates in 2)."""
    if mate is not None:
        return f"#{mate}" if mate > 0 else f"-#{abs(mate)}"
    if cp is not None:
        return f"{cp / 100:+.2f}"
    return "?"


def describe_score(cp: int | None, mate: int | None) -> str:
    """Short Azerbaijani meaning of a score."""
    if mate is not None:
        return "Ağ mat edir" if mate > 0 else "Qara mat edir"
    if cp is None:
        return ""
    if abs(cp) < 30:
        return "Mövqe bərabərdir"
    side = "Ağ" if cp > 0 else "Qara"
    if abs(cp) < 100:
        return f"{side} bir az üstündür"
    if abs(cp) < 300:
        return f"{side} üstündür"
    return f"{side} qələbəyə yaxındır"


def bar_fraction(cp: int | None, mate: int | None) -> float:
    """How much of the eval bar is White's: 0.0 (all Black) .. 1.0 (all White)."""
    if mate is not None:
        return 1.0 if mate > 0 else 0.0
    if cp is None:
        return 0.5
    return 1 / (1 + math.exp(-0.00368208 * cp))
