#!/usr/bin/env bash
# Builds dist/PhotoSorter-x86_64.AppImage from the PyInstaller output.
# Requires: pyinstaller output in dist/PhotoSorter, and appimagetool on PATH.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
APPDIR="$ROOT/build/AppDir"

rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
cp -r "$ROOT/dist/PhotoSorter/." "$APPDIR/usr/bin/"

cat > "$APPDIR/AppRun" <<'APPRUN'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/bin/PhotoSorter" "$@"
APPRUN
chmod +x "$APPDIR/AppRun"

cat > "$APPDIR/photosorter.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Photo Sorter
Exec=PhotoSorter
Icon=photosorter
Categories=Graphics;Photography;
DESKTOP

# Placeholder icon so appimagetool accepts the AppDir.
python3 -c "from PIL import Image; Image.new('RGB',(256,256),(40,40,40)).save('$APPDIR/photosorter.png')"

appimagetool "$APPDIR" "$ROOT/dist/PhotoSorter-x86_64.AppImage"
