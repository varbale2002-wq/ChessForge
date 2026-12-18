from chessforge.infrastructure.database import OpeningRepository, default_db_path
from chessforge.modules.sample_openings import italian_game

repo = OpeningRepository(default_db_path())
repo.save(italian_game())

print(f"Database faylı: {default_db_path()}")
print(f"Saxlanmış açılışlar: {repo.list_names()}")

opening = repo.get("İtalyan oyunu")
print(f"\n{opening.name}: {len(opening.variations)} variant")
for variation in opening.variations:
    print(f"- {variation.name}: {variation.idea}")
