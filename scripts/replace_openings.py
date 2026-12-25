"""Replace ALL openings with the ECO dataset. The old ones are saved to a backup file first.

Close the app first.   python scripts/replace_openings.py
Restore a backup:      python scripts/replace_openings.py --restore backup-openings-....json
"""

import argparse
from datetime import datetime
from pathlib import Path

from chessforge.infrastructure.database import OpeningRepository, default_db_path
from chessforge.modules.sample_openings import all_samples
from chessforge.services.openings import OpeningService
from chessforge.services.repertoire_import import (
    ALIASES,
    builtin_repertoire_path,
    load_openings,
)

RESOURCES = Path(__file__).resolve().parent.parent / "src" / "chessforge" / "resources"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--file",
        "--restore",
        dest="restore",
        type=Path,
        help="load this JSON file instead of the default (also restores a backup)",
    )
    args = parser.parse_args()

    source = args.restore or RESOURCES / "italian_game.json"
    new_openings = load_openings(source)
    service = OpeningService(OpeningRepository(default_db_path()))
    lines = sum(len(opening.variations) for opening in new_openings)
    print(f"Yüklənəcək: {len(new_openings)} açılış, {lines} variant ({source.name})")
    print(f"Hazırda bazada {len(service.list_names())} açılış var. HAMISI silinəcək.")
    if input("Davam etmək üçün 'beli' yaz: ").strip().lower() != "beli":
        print("Ləğv edildi, heç nə dəyişmədi.")
        return

    backup = default_db_path().parent / f"backup-openings-{datetime.now():%Y%m%d-%H%M%S}.json"
    count = service.export_all(backup)
    print(f"Ehtiyat nüsxə: {backup} ({count} açılış)")

    old_names = [opening.name for opening in load_openings(builtin_repertoire_path())]
    old_names += list(ALIASES) + list(ALIASES.values())
    old_names += [opening.name for opening in all_samples()]
    service.replace_all(new_openings, dismiss_names=old_names)
    print("Hazırdır. Proqramı aça bilərsən.")


if __name__ == "__main__":
    main()
