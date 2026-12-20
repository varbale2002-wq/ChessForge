"""Result of an engine analysis and how to show the score."""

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
