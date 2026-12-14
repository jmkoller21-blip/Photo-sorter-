"""Per-photo measurements: sharpness and perceptual hash."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import imagehash
import numpy as np
from PIL import Image

from .loader import load_rgb


@dataclass
class PhotoStats:
    path: Path
    sharpness: float        # variance of the Laplacian; higher is sharper
    phash: imagehash.ImageHash


def sharpness(rgb: np.ndarray) -> float:
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def analyze_photo(path: Path) -> PhotoStats:
    rgb = load_rgb(path)
    return PhotoStats(
        path=path,
        sharpness=sharpness(rgb),
        phash=imagehash.phash(Image.fromarray(rgb)),
    )
