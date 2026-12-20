"""SQLite storage for tactic positions (same database file as the openings)."""

from collections.abc import Iterable
from pathlib import Path

from sqlalchemy import Integer, String, Text, UniqueConstraint, create_engine, func, select
from sqlalchemy.orm import Mapped, mapped_column, sessionmaker

from chessforge.domain.tactics import THEMES, TacticPosition
from chessforge.infrastructure.database import Base


class TacticRow(Base):
    __tablename__ = "tactics"
    __table_args__ = (UniqueConstraint("fen", "solution"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    fen: Mapped[str] = mapped_column(String(120))
    solution: Mapped[str] = mapped_column(Text)  # UCI moves separated by spaces
    themes: Mapped[str] = mapped_column(Text, default=",")  # ",fork,pin," so one theme is searchable
    level: Mapped[int] = mapped_column(Integer, default=2)
    title: Mapped[str] = mapped_column(String(200), default="")
    source: Mapped[str] = mapped_column(String(200), default="")
    comment: Mapped[str] = mapped_column(Text, default="")


def _themes_to_text(themes: list[str]) -> str:
    return "," + "".join(f"{key}," for key in themes)


def _themes_from_text(text: str) -> list[str]:
    return [key for key in text.split(",") if key]


def _to_row(position: TacticPosition) -> TacticRow:
    return TacticRow(
        fen=position.fen,
        solution=" ".join(position.solution),
        themes=_themes_to_text(position.themes),
        level=position.level,
        title=position.title,
        source=position.source,
        comment=position.comment,
    )


def _to_domain(row: TacticRow) -> TacticPosition:
    return TacticPosition(
        fen=row.fen,
        solution=row.solution.split(),
        themes=_themes_from_text(row.themes),
        level=row.level,
        title=row.title,
        source=row.source,
        comment=row.comment,
        id=row.id,
    )


class TacticRepository:
    """Saves and loads tactic positions. With no path, uses an in-memory database."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        if db_path is None:
            url = "sqlite://"
        else:
            path = Path(db_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite:///{path}"
        self._engine = create_engine(url)
        Base.metadata.create_all(self._engine)
        self._sessions = sessionmaker(self._engine)

    @staticmethod
    def _filters(theme: str | None, level: int | None) -> list:
        conditions = []
        if theme is not None:
            conditions.append(TacticRow.themes.contains(f",{theme},", autoescape=True))
        if level is not None:
            conditions.append(TacticRow.level == level)
        return conditions

    @staticmethod
    def _key_exists(session, fen: str, solution: str, except_id: int | None = None) -> bool:
        query = select(TacticRow.id).where(TacticRow.fen == fen, TacticRow.solution == solution)
        if except_id is not None:
            query = query.where(TacticRow.id != except_id)
        return session.scalar(query) is not None

    def add(self, position: TacticPosition) -> bool:
        """Store a position. Returns False if the same FEN and solution already exist."""
        row = _to_row(position)
        with self._sessions.begin() as session:
            if self._key_exists(session, row.fen, row.solution):
                return False
            session.add(row)
            session.flush()
            position.id = row.id
            return True

    def add_many(self, positions: Iterable[TacticPosition]) -> tuple[int, int]:
        """Store many positions in one transaction. Returns (added, skipped)."""
        added = skipped = 0
        new_rows: list[tuple[TacticPosition, TacticRow]] = []
        with self._sessions.begin() as session:
            known = {
                (fen, solution)
                for fen, solution in session.execute(select(TacticRow.fen, TacticRow.solution))
            }
            for position in positions:
                row = _to_row(position)
                key = (row.fen, row.solution)
                if key in known:
                    skipped += 1
                    continue
                known.add(key)
                new_rows.append((position, row))
                added += 1
            session.add_all([row for _, row in new_rows])
            session.flush()
            for position, row in new_rows:
                position.id = row.id
        return added, skipped

    def get(self, position_id: int) -> TacticPosition | None:
        with self._sessions() as session:
            row = session.get(TacticRow, position_id)
            return _to_domain(row) if row is not None else None

    def find(
        self,
        theme: str | None = None,
        level: int | None = None,
        limit: int | None = None,
        offset: int = 0,
    ) -> list[TacticPosition]:
        query = (
            select(TacticRow)
            .where(*self._filters(theme, level))
            .order_by(TacticRow.id)
            .offset(offset)
        )
        if limit is not None:
            query = query.limit(limit)
        with self._sessions() as session:
            return [_to_domain(row) for row in session.scalars(query)]

    def find_random(
        self, theme: str | None = None, level: int | None = None, limit: int | None = None
    ) -> list[TacticPosition]:
        """Random positions (in random order) of a theme and level."""
        query = select(TacticRow).where(*self._filters(theme, level)).order_by(func.random())
        if limit is not None:
            query = query.limit(limit)
        with self._sessions() as session:
            return [_to_domain(row) for row in session.scalars(query)]

    def ids(self, theme: str | None = None, level: int | None = None) -> list[int]:
        query = select(TacticRow.id).where(*self._filters(theme, level)).order_by(TacticRow.id)
        with self._sessions() as session:
            return list(session.scalars(query))

    def count(self, theme: str | None = None, level: int | None = None) -> int:
        query = select(func.count()).select_from(TacticRow).where(*self._filters(theme, level))
        with self._sessions() as session:
            return session.scalar(query) or 0

    def count_by_theme(self) -> dict[str, int]:
        return {theme.key: self.count(theme=theme.key) for theme in THEMES}

    def update(self, position: TacticPosition) -> bool:
        """Save changes of a stored position. Returns False if it no longer exists."""
        if position.id is None:
            raise ValueError("Yeniləmək üçün mövqenin id-si olmalıdır")
        new = _to_row(position)
        with self._sessions.begin() as session:
            row = session.get(TacticRow, position.id)
            if row is None:
                return False
            if self._key_exists(session, new.fen, new.solution, except_id=row.id):
                raise ValueError("Eyni mövqe və həll artıq var")
            row.fen = new.fen
            row.solution = new.solution
            row.themes = new.themes
            row.level = new.level
            row.title = new.title
            row.source = new.source
            row.comment = new.comment
            return True

    def delete(self, position_id: int) -> bool:
        with self._sessions.begin() as session:
            row = session.get(TacticRow, position_id)
            if row is None:
                return False
            session.delete(row)
            return True
