"""Discover photos and load them as RGB arrays for analysis."""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

RAW_EXTENSIONS = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2", ".raf"}
JPEG_EXTENSIONS = {".jpg", ".jpeg"}
PHOTO_EXTENSIONS = RAW_EXTENSIONS | JPEG_EXTENSIONS


def discover(folder: Path) -> list[Path]:
    """Return photo files directly inside folder, sorted by name."""
    return sorted(
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in PHOTO_EXTENSIONS
    )


def load_rgb(path: Path, max_side: int = 1024) -> np.ndarray:
    """Load a photo as an RGB uint8 array, downscaled so the longest side is max_side.

    RAW files use the embedded JPEG preview, which is fast and enough for analysis.
    """
    if path.suffix.lower() in RAW_EXTENSIONS:
        import rawpy
        with rawpy.imread(str(path)) as raw:
            thumb = raw.extract_thumb()
        if thumb.format == rawpy.ThumbFormat.JPEG:
            from io import BytesIO
            img = Image.open(BytesIO(thumb.data))
        else:
            img = Image.fromarray(thumb.data)
    else:
        img = Image.open(path)

    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    return np.asarray(img)
