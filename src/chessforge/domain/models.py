"""ChessForge domain models: Player, Game, Variation and Opening."""

import datetime
import re
from dataclasses import dataclass, field
from typing import Literal

import chess

from chessforge.domain.rules import line_to_fen

Result = Literal["1-0", "0-1", "1/2-1/2", "*"]
Color = Literal["white", "black"]

VALID_RESULTS = ("1-0", "0-1", "1/2-1/2", "*")
VALID_COLORS = ("white", "black")
ECO_PATTERN = re.compile(r"^[A-E]\d{2}$")


@dataclass
class Player:
    name: str
    rating: int | None = None
    federation: str | None = None
    id: int | None = None

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Player name cannot be empty")
        if self.rating is not None and not 0 <= self.rating <= 4000:
            raise ValueError(f"Rating out of range: {self.rating}")


@dataclass
class Game:
    white: Player
    black: Player
    result: Result = "*"
    played_on: datetime.date | None = None
    pgn: str = ""

    def __post_init__(self) -> None:
        if self.result not in VALID_RESULTS:
            raise ValueError(f"Invalid result: {self.result!r}")


@dataclass
class Variation:
    """One line inside an opening, with the idea behind it."""

    name: str
    moves: list[str]  # SAN moves, e.g. ["e4", "e5", "Nf3"]
    idea: str = ""
    notes: list[str] = field(default_factory=list)  # notes[i] explains moves[i]
    # mistakes[i][san] explains why `san` is a bad alternative to moves[i]
    mistakes: dict[int, dict[str, str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Variation name cannot be empty")
        if not self.moves:
            raise ValueError("Variation must have at least one move")
        if len(self.notes) > len(self.moves):
            raise ValueError("A variation cannot have more notes than moves")
        self.notes = self.notes + [""] * (len(self.moves) - len(self.notes))
        # Raises IllegalMoveError (a ValueError) if any move cannot be played.
        self.final_fen = line_to_fen(self.moves)
        self._validate_mistakes()

    def _validate_mistakes(self) -> None:
        for index in self.mistakes:
            if not 0 <= index < len(self.moves):
                raise ValueError(f"Mistake index out of range: {index}")
        board = chess.Board()
        for index, line_san in enumerate(self.moves):
            for wrong_san, why in self.mistakes.get(index, {}).items():
                if wrong_san == line_san:
                    raise ValueError(f"{wrong_san} is the line move at {index}")
                if not why.strip():
                    raise ValueError(f"Empty mistake note for {wrong_san}")
                board.parse_san(wrong_san)  # ValueError if not legal here
            board.push_san(line_san)


@dataclass
class EndgameTopic:
    """One topic of the endgame theory section of an opening."""

    title: str
    text: str = ""
    fen: str = ""  # optional position to show on the board

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Endgame topic title cannot be empty")
        if self.fen:
            chess.Board(self.fen)  # ValueError if the FEN is invalid


@dataclass
class ModelGame:
    """A famous game that shows an opening in practice."""

    title: str
    white: str
    black: str
    moves: list[str]
    result: Result = "*"
    event: str = ""
    date: str = ""  # free text, e.g. "2021-04-29"
    summary: str = ""
    notes: list[str] = field(default_factory=list)  # notes[i] explains moves[i]

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Game title cannot be empty")
        if self.result not in VALID_RESULTS:
            raise ValueError(f"Invalid result: {self.result!r}")
        if not self.moves:
            raise ValueError("A game must have at least one move")
        if len(self.notes) > len(self.moves):
            raise ValueError("A game cannot have more notes than moves")
        self.notes = self.notes + [""] * (len(self.moves) - len(self.notes))
        self.final_fen = line_to_fen(self.moves)  # raises if a move is illegal

    def as_variation(self) -> Variation:
        """The same game as a Variation, so LinePlayer can show it step by step."""
        return Variation(
            name=self.title, moves=list(self.moves), idea=self.summary, notes=list(self.notes)
        )


@dataclass
class Opening:
    name: str
    color: Color
    eco: str | None = None
    idea: str = ""  # the main plan: why do we play this opening?
    variations: list[Variation] = field(default_factory=list)
    endgames: list[EndgameTopic] = field(default_factory=list)
    games: list[ModelGame] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Opening name cannot be empty")
        if self.color not in VALID_COLORS:
            raise ValueError(f"Invalid color: {self.color!r}")
        if self.eco is not None and not ECO_PATTERN.match(self.eco):
            raise ValueError(f"Invalid ECO code: {self.eco!r}")

    def add_variation(self, variation: Variation) -> None:
        self.variations.append(variation)

    def add_endgame(self, topic: EndgameTopic) -> None:
        self.endgames.append(topic)

    def add_game(self, game: ModelGame) -> None:
        self.games.append(game)
