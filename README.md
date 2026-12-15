# Photo Sorter

A desktop app that helps sort photo shoots (100–400 photos) for editing.
Runs on Windows and Linux. Reads RAW (CR2, NEF, ARW, DNG, ...) and JPEG files.

## Goals
- Flag blurry shots.
- Group bursts and near-duplicate shots.
- Tag subjects with a local model (planned).
- Gallery view to review groups and override AI decisions.
- Write sorted folders only after the user confirms. Originals are never modified or deleted.

## Status
- [x] Core engine: file discovery, RAW/JPEG loading, sharpness scoring, perceptual-hash grouping
- [x] Subject tagging: works with a local ONNX classifier (see below)
- [x] PySide6 gallery: grid, blurry/decision filters, keep/reject/unsorted (K/R/U keys), preview
- [x] Apply step: copies Keep/ and Reject/ after a confirmation summary; never moves or deletes originals
- [x] Packaging: PyInstaller build (Linux verified), Inno Setup script for Windows, AppImage script, GitHub Actions workflow
- [ ] Windows installer and AppImage not yet verified by a real build (see Packaging)

## Subject tagging
No model is bundled. To enable tags, place an ONNX image classifier and a labels file (one label per line) at:
- `~/.photo_sorter/model.onnx`
- `~/.photo_sorter/labels.txt`

Without them, the app runs with blur and grouping only.

## Usage
    python -m photo_sorter analyze /path/to/shoot     # scan and write the index
    python -m photo_sorter gallery /path/to/shoot     # review, then Apply

## Packaging
    pyinstaller packaging/photo_sorter.spec --noconfirm
- Windows: compile `packaging/windows/installer.iss` with Inno Setup (`iscc`) to get `dist/PhotoSorter-Setup.exe`.
- Linux: `packaging/linux/build_appimage.sh` (needs `appimagetool`).
- CI: pushing a `v*` tag (e.g. `v0.2.0`) builds `PhotoSorter-Setup.exe` (Windows) and `photo-sorter_<version>_amd64.deb` (Linux), then attaches both to a GitHub Release.
- Build the `.deb` locally: `packaging/linux/build_deb.sh 0.2.0` (after PyInstaller).

## Development
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m photo_sorter analyze /path/to/shoot
    python -m pytest

Analysis writes `photo_sorter_index.json` inside the shoot folder. Nothing else is changed.
