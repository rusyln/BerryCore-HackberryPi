#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
if [[ "$(uname -s)" != Linux ]]; then echo 'BerryCore installer supports Linux.' >&2; exit 1; fi
PYTHON="$(command -v python3 || true)"
[[ -n "$PYTHON" ]] || { echo 'python3 is required.' >&2; exit 1; }
"$PYTHON" -c 'import sys; assert sys.version_info >= (3,9), "Python 3.9 or newer required"' || exit 1
if ! command -v apt-get >/dev/null || ! command -v dpkg-query >/dev/null; then echo 'Install python3-venv, python3-pyqt5, python3-psutil, iw, iproute2, usbutils, util-linux for this distribution.' >&2; exit 1; fi
MISSING=()
for package in python3-venv python3-pyqt5 python3-psutil iw iproute2 usbutils util-linux; do dpkg-query -W -f='${Status}' "$package" 2>/dev/null | grep -q 'install ok installed' || MISSING+=("$package"); done
if ((${#MISSING[@]})); then echo "Required packages: ${MISSING[*]}"; sudo apt-get update; sudo apt-get install -y "${MISSING[@]}"; fi
BASE="${XDG_DATA_HOME:-$HOME/.local/share}/berrycore"; BIN="${HOME}/.local/bin"; APPS="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
mkdir -p "$BASE" "$BIN" "$APPS"
python3 -m venv --system-site-packages "$BASE/venv"
"$BASE/venv/bin/pip" install --no-deps "$ROOT"
cat > "$BIN/berrycore" <<EOF
#!/usr/bin/env bash
exec "$BASE/venv/bin/berrycore" "\$@"
EOF
chmod +x "$BIN/berrycore"
sed "s|^Exec=.*|Exec=$BIN/berrycore|" "$ROOT/desktop/berrycore.desktop" > "$APPS/berrycore.desktop"
command -v update-desktop-database >/dev/null && update-desktop-database "$APPS" || true
"$BIN/berrycore" --version
echo "Installed. Ensure $BIN is on PATH; launch with berrycore."
