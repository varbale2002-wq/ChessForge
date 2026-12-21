"""Tactics: the motifs and positions with their solutions (no GUI, no database)."""

from dataclasses import dataclass, field

import chess

from chessforge.domain.models import Color


@dataclass(frozen=True)
class Theme:
    key: str
    name: str  # Azerbaijani label
    english: str
    description: str


THEMES: tuple[Theme, ...] = (
    Theme(
        "shutting_in", "Qapanma", "Shutting in",
        "Rəqib fiqurunun (çox vaxt şahın) çıxış xanaları bağlanır, "
        "fiqur tələyə düşür və ya mat olur.",
    ),
    Theme(
        "opening_lines", "Xətlərin açılması", "Opening files, ranks or diagonals",
        "Şaquli, üfüqi və ya diaqonal xətti açmaq üçün fiquru kənara çəkmək və ya qurban vermək.",
    ),
    Theme(
        "magnet", "Maqnit", "The magnet",
        "Qurban verib rəqib fiqurunu (çox vaxt şahı) lazım olan xanaya cəlb etmək.",
    ),
    Theme(
        "removing_defender", "Müdafiəçinin aradan qaldırılması", "Removing the defender",
        "Hədəfi qoruyan fiquru tutmaq, dəf etmək və ya yayındırmaq.",
    ),
    Theme(
        "gain_of_tempo", "Templə qazanma", "Gain of tempo",
        "Təhdid yaradan gedişlə vaxt qazanıb növbəti gedişi də öz xeyrinə etmək.",
    ),
    Theme(
        "fork", "Vilka", "Fork",
        "Bir fiqur eyni anda iki və ya daha çox rəqib fiqura hücum edir.",
    ),
    Theme(
        "discovered_attack", "Açılmış hücum", "Discovered attack",
        "Bir fiqur kənara çəkiləndə arxasındakı fiqurun hücumu açılır.",
    ),
    Theme(
        "pin", "Bağlama", "Pin",
        "Hücum altındakı fiqur arxasındakı daha qiymətli fiquru (və ya şahı) "
        "qoruduğu üçün yerindən tərpənə bilmir.",
    ),
    Theme(
        "counter_threat", "Əks-təhdid", "Counter-threat",
        "Rəqibin təhdidinə daha güclü və ya eyni dərəcədə güclü öz təhdidi ilə cavab vermək.",
    ),
    Theme(
        "lifeline", "Xilas yolu", "Lifeline",
        "Təhlükə altındakı fiqur taktiki gediş ardıcıllığı sayəsində xilas olur. "
        "(Kitabın öz termini, istəsən öz sözünlə dəyişə bilərsən.)",
    ),
    Theme(
        "stalemate", "Pat", "Stalemate",
        "Pis vəziyyətdəki tərəf pat yaradıb bərabərliyə çatır.",
    ),
    Theme(
        "pawn_promotion", "Piyadanın çevrilməsi", "Pawn promotion",
        "Piyadanın son cərgəyə çatıb fiqura çevrilməsi taktikanın əsasını təşkil edir.",
    ),
    Theme(
        "zugzwang", "Sugsvang", "Zugzwang",
        "Növbəsi gələn tərəf hər hansı gediş etməyə məcbur olur və vəziyyəti pisləşir.",
    ),
)

THEME_BY_KEY = {theme.key: theme for theme in THEMES}

# The three difficulty levels used by the Woodpecker book.
LEVELS = {1: "Asan", 2: "Orta", 3: "Çətin"}


@dataclass
class TacticPosition:
    """A position where the side to move has a winning (or saving) idea.

    `solution` holds UCI moves from the FEN: the solver's move first, then the
    opponent's reply, then the solver's next move, and so on.
    """

    fen: str
    solution: list[str]
    themes: list[str] = field(default_factory=list)
    level: int = 2
    title: str = ""
    source: str = ""
    comment: str = ""
    id: int | None = None

    def __post_init__(self) -> None:
        try:
            board = chess.Board(self.fen)
        except ValueError as error:
            raise ValueError(f"Yanlış FEN: {self.fen!r}") from error
        if not board.is_valid():
            raise ValueError(f"Mümkün olmayan mövqe: {self.fen!r}")
        self.fen = board.fen()

        if not self.solution:
            raise ValueError("Həll boş ola bilməz")
        for uci in self.solution:
            try:
                move = chess.Move.from_uci(uci)
            except ValueError as error:
                raise ValueError(f"Yanlış gediş: {uci!r}") from error
            if move not in board.legal_moves:
                raise ValueError(f"Həlldə qeyri-qanuni gediş: {uci}")
            board.push(move)

        unknown = [key for key in self.themes if key not in THEME_BY_KEY]
        if unknown:
            raise ValueError(f"Naməlum mövzu: {', '.join(unknown)}")
        self.themes = list(dict.fromkeys(self.themes))  # no duplicates, order kept

        if self.level not in LEVELS:
            raise ValueError(f"Çətinlik 1, 2 və ya 3 olmalıdır: {self.level}")

    @property
    def solver_color(self) -> Color:
        return "white" if chess.Board(self.fen).turn == chess.WHITE else "black"

    @property
    def solver_move_indexes(self) -> list[int]:
        """Positions in `solution` that the solver has to play."""
        return list(range(0, len(self.solution), 2))

    @property
    def solver_move_count(self) -> int:
        return len(self.solver_move_indexes)

    def solution_san(self) -> list[str]:
        """The solution in SAN, for showing to the user."""
        board = chess.Board(self.fen)
        result = []
        for uci in self.solution:
            move = chess.Move.from_uci(uci)
            result.append(board.san(move))
            board.push(move)
        return result
