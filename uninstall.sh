#!/usr/bin/env bash
set -euo pipefail
BASE="${XDG_DATA_HOME:-$HOME/.local/share}/berrycore"
rm -f "$HOME/.local/bin/berrycore" "${XDG_DATA_HOME:-$HOME/.local/share}/applications/berrycore.desktop"
rm -rf "$BASE"
read -r -p 'Remove BerryCore settings and logs too? [y/N] ' answer
if [[ "$answer" =~ ^[Yy]$ ]]; then rm -rf "${XDG_CONFIG_HOME:-$HOME/.config}/berrycore" "${XDG_STATE_HOME:-$HOME/.local/state}/berrycore"; fi
echo 'BerryCore uninstalled. System packages were left intact.'
