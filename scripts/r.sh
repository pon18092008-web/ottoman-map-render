#!/bin/sh
# обёртка: scripts/r.sh <аргументы render.py>
cd "$(dirname "$0")/.."
exec uv run -q --with numpy --with pillow --with shapely --with pyproj --with matplotlib python scripts/render.py "$@"
