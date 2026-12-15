#!/usr/bin/env bash
# Builds dist/photo-sorter_<version>_amd64.deb from the PyInstaller output in dist/PhotoSorter.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
VERSION="${1:-0.2.0}"
PKG="$ROOT/build/deb/photo-sorter_${VERSION}_amd64"

rm -rf "$PKG"
mkdir -p "$PKG/DEBIAN" "$PKG/opt/photo-sorter" "$PKG/usr/bin" "$PKG/usr/share/applications"
cp -r "$ROOT/dist/PhotoSorter/." "$PKG/opt/photo-sorter/"
ln -s /opt/photo-sorter/PhotoSorter "$PKG/usr/bin/photo-sorter"

cat > "$PKG/usr/share/applications/photo-sorter.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Photo Sorter
Exec=/opt/photo-sorter/PhotoSorter
Categories=Graphics;Photography;
Terminal=false
DESKTOP

cat > "$PKG/DEBIAN/control" <<CONTROL
Package: photo-sorter
Version: ${VERSION}
Section: graphics
Priority: optional
Architecture: amd64
Maintainer: Photo Sorter <noreply@example.com>
Depends: libgl1, libegl1, libxkbcommon0, libxcb-cursor0, libdbus-1-3, libfontconfig1
Description: Sort and cull photo shoots
 Flags blurry shots, groups bursts, and copies keep/reject folders after review.
CONTROL

mkdir -p "$ROOT/dist"
dpkg-deb --build --root-owner-group "$PKG" "$ROOT/dist/photo-sorter_${VERSION}_amd64.deb"
