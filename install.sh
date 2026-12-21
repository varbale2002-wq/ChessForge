#!/usr/bin/env bash
# ChessForge quraşdırma skripti (Fedora, Debian, Kali, Ubuntu)
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
say() { printf '\n==> %s\n' "$1"; }

say "Python yoxlanılır"
PY="${PYTHON:-python3}"
command -v "$PY" > /dev/null || { echo "python3 tapılmadı."; exit 1; }
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' \
    || { echo "Python 3.12 və ya daha yeni lazımdır."; exit 1; }

say "Sistem paketləri"
. /etc/os-release
FAMILY="${ID} ${ID_LIKE:-}"
PM=""
PKGS=""
case "$FAMILY" in
    *fedora*|*rhel*) PM="sudo dnf install -y"; PKGS="stockfish xcb-util-cursor" ;;
    *debian*|*kali*|*ubuntu*) PM="sudo apt install -y"; PKGS="stockfish libxcb-cursor0 python3-venv" ;;
esac
if [ -n "$PM" ]; then
    echo "Lazım olan paketlər: $PKGS"
    read -r -p "İndi quraşdırılsın? (sudo parolu soruşula bilər) [y/N] " answer
    if [ "$answer" = "y" ] || [ "$answer" = "Y" ]; then
        $PM $PKGS
    fi
else
    echo "Distro tanınmadı. Əl ilə quraşdır: stockfish, xcb-cursor kitabxanası, python venv."
fi

say "Virtual mühit və asılılıqlar"
"$PY" -m venv .venv \
    || { echo "venv yaradıla bilmədi. Debian/Kali-də: sudo apt install python3-venv"; exit 1; }
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install -e .

say "Qısayol yaradılır"
BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"
mkdir -p "$BIN" "$APPS"
cat > "$BIN/chessforge" << LAUNCH
#!/usr/bin/env bash
exec "$HERE/.venv/bin/python" -m chessforge.main "\$@"
LAUNCH
chmod +x "$BIN/chessforge"
cat > "$APPS/chessforge.desktop" << DESK
[Desktop Entry]
Type=Application
Name=ChessForge
Comment=Şahmat akademiyası
Exec=$BIN/chessforge
Icon=applications-games
Terminal=false
Categories=Game;BoardGame;
DESK

say "Hazırdır"
echo "Proqramı tətbiqlər menyusundan ('ChessForge') və ya terminalda 'chessforge' yazıb aça bilərsən."
command -v stockfish > /dev/null || echo "Diqqət: stockfish tapılmadı, Analiz bölməsi işləməyəcək."
