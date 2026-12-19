#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
VERSION="$(cat VERSION)"; mkdir -p dist release
python3 -m build --outdir dist
zip -qr "release/berrycore-v${VERSION}.zip" . -x '.git/*' 'dist/*' 'release/*' '.venv/*' '*__pycache__*' '.pytest_cache/*' '*.egg-info/*'
tar -czf "release/berrycore-v${VERSION}.tar.gz" --exclude=.git --exclude=dist --exclude=release --exclude=.venv --exclude=__pycache__ --exclude=.pytest_cache --exclude='*.egg-info' .
(cd release && sha256sum * > SHA256SUMS.txt)
