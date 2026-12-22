"""SQLite storage for openings and their variations."""

import json
from pathlib import Path

from sqlalchemy import ForeignKey, String, Text, create_engine, delete, inspect, select, text
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    sessionmaker,
)

from chessforge.domain.models import Opening, Variation


def default_db_path() -> Path:
    return Path.home() / ".local" / "share" / "chessforge" / "chessforge.db"


class Base(DeclarativeBase):
    pass


class OpeningRow(Base):
    __tablename__ = "openings"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    color: Mapped[str] = mapped_column(String(5))
    eco: Mapped[str | None] = mapped_column(String(3))
    idea: Mapped[str] = mapped_column(Text, default="")
    variations: Mapped[list["VariationRow"]] = relationship(
        back_populates="opening",
        cascade="all, delete-orphan",
        order_by="VariationRow.position",
    )


class VariationRow(Base):
    __tablename__ = "variations"

    id: Mapped[int] = mapped_column(primary_key=True)
    opening_id: Mapped[int] = mapped_column(ForeignKey("openings.id"))
    position: Mapped[int]  # keeps the order of lines inside an opening
    name: Mapped[str] = mapped_column(String(200))
    moves: Mapped[str] = mapped_column(Text)  # SAN moves separated by spaces
    idea: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="[]")  # JSON list of strings
    # JSON object: {"move index": {"wrong san": "why it is wrong"}}
    mistakes: Mapped[str] = mapped_column(Text, default="{}")
    opening: Mapped[OpeningRow] = relationship(back_populates="variations")


class DismissedRow(Base):
    """A seed opening (moves == "") or seed line the user removed; never re-added."""

    __tablename__ = "dismissed"

    id: Mapped[int] = mapped_column(primary_key=True)
    opening_name: Mapped[str] = mapped_column(String(200))
    moves: Mapped[str] = mapped_column(Text, default="")  # SAN moves, or "" for the opening


def _to_row(opening: Opening) -> OpeningRow:
    return OpeningRow(
        name=opening.name,
        color=opening.color,
        eco=opening.eco,
        idea=opening.idea,
        variations=[
            VariationRow(
                position=index,
                name=variation.name,
                moves=" ".join(variation.moves),
                idea=variation.idea,
                notes=json.dumps(variation.notes, ensure_ascii=False),
                mistakes=json.dumps(
                    {str(i): notes for i, notes in variation.mistakes.items()},
                    ensure_ascii=False,
                ),
            )
            for index, variation in enumerate(opening.variations)
        ],
    )


def _to_domain(row: OpeningRow) -> Opening:
    opening = Opening(name=row.name, color=row.color, eco=row.eco, idea=row.idea)
    for variation in row.variations:
        opening.add_variation(
            Variation(
                name=variation.name,
                moves=variation.moves.split(),
                idea=variation.idea,
                notes=json.loads(variation.notes),
                mistakes={
                    int(i): notes
                    for i, notes in json.loads(variation.mistakes or "{}").items()
                },
            )
        )
    return opening


class OpeningRepository:
    """Saves and loads openings. With no path, uses a throwaway in-memory database."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        if db_path is None:
            url = "sqlite://"
        else:
            path = Path(db_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"sqlite:///{path}"
        self._engine = create_engine(url)
        Base.metadata.create_all(self._engine)
        self._add_missing_columns()
        self._sessions = sessionmaker(self._engine)

    def _add_missing_columns(self) -> None:
        """Databases made by older versions lack newer columns; add them in place."""
        columns = {column["name"] for column in inspect(self._engine).get_columns("variations")}
        if "mistakes" not in columns:
            with self._engine.begin() as connection:
                connection.execute(
                    text("ALTER TABLE variations ADD COLUMN mistakes TEXT NOT NULL DEFAULT '{}'")
                )

    def save(self, opening: Opening) -> None:
        """Insert the opening, or replace the stored one with the same name."""
        with self._sessions.begin() as session:
            existing = session.scalar(select(OpeningRow).where(OpeningRow.name == opening.name))
            if existing is not None:
                session.delete(existing)
                session.flush()
            session.add(_to_row(opening))

    def get(self, name: str) -> Opening | None:
        with self._sessions() as session:
            row = session.scalar(select(OpeningRow).where(OpeningRow.name == name))
            return _to_domain(row) if row is not None else None

    def list_names(self) -> list[str]:
        with self._sessions() as session:
            return list(session.scalars(select(OpeningRow.name).order_by(OpeningRow.name)))

    def delete(self, name: str) -> bool:
        with self._sessions.begin() as session:
            row = session.scalar(select(OpeningRow).where(OpeningRow.name == name))
            if row is None:
                return False
            session.delete(row)
            return True


    def dismiss(self, opening_name: str, moves: list[str] | None = None) -> None:
        """Remember that an opening (or one of its lines) was removed by the user."""
        key = " ".join(moves) if moves else ""
        with self._sessions.begin() as session:
            exists = session.scalar(
                select(DismissedRow).where(
                    DismissedRow.opening_name == opening_name, DismissedRow.moves == key
                )
            )
            if exists is None:
                session.add(DismissedRow(opening_name=opening_name, moves=key))

    def is_opening_dismissed(self, name: str) -> bool:
        with self._sessions() as session:
            row = session.scalar(
                select(DismissedRow).where(
                    DismissedRow.opening_name == name, DismissedRow.moves == ""
                )
            )
            return row is not None

    def dismissed_lines(self, name: str) -> list[list[str]]:
        with self._sessions() as session:
            rows = session.scalars(
                select(DismissedRow.moves).where(
                    DismissedRow.opening_name == name, DismissedRow.moves != ""
                )
            )
            return [row.split() for row in rows]

    def clear_all(self) -> None:
        """Remove every opening, every line and every 'dismissed' mark."""
        with self._sessions.begin() as session:
            for row in session.scalars(select(OpeningRow)).all():
                session.delete(row)  # the lines go with it (cascade)
            session.execute(delete(DismissedRow))
