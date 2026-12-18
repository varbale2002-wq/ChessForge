from chessforge.modules.sample_openings import italian_game

italian = italian_game()
print(f"{italian.name} ({italian.eco}), {italian.color}")
print(f"İdeya: {italian.idea}\n")
for v in italian.variations:
    print(f"- {v.name}: {' '.join(v.moves)}")
    print(f"  İdeya: {v.idea}\n")
