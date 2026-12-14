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
- [ ] Subject tagging with a local ONNX model
- [ ] PySide6 gallery UI
- [ ] Apply step (writes sorted folders after confirmation)
- [ ] Windows installer and Linux AppImage

## Development
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python -m photo_sorter analyze /path/to/shoot
    python -m pytest

Analysis writes `photo_sorter_index.json` inside the shoot folder. Nothing else is changed.
