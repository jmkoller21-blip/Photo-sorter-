"""Build and save the analysis index for a shoot folder."""
from __future__ import annotations

import json
from pathlib import Path

from .analysis import analyze_photo
from .loader import load_rgb
from .grouping import group_similar
from .loader import discover

INDEX_NAME = "photo_sorter_index.json"
BLUR_THRESHOLD = 100.0  # Laplacian variance below this is flagged as likely blurry


def build_index(folder: Path, tagger=None) -> dict:
    files = discover(folder)
    stats = []
    for path in files:
        try:
            stats.append(analyze_photo(path))
        except Exception as exc:  # keep going past unreadable files
            print(f"skip {path.name}: {exc}")

    groups = group_similar(stats)
    photos = []
    for group_id, group in enumerate(groups):
        best = max(group, key=lambda s: s.sharpness)
        for s in group:
            photos.append({
                "file": s.path.name,
                "sharpness": round(s.sharpness, 2),
                "blurry": s.sharpness < BLUR_THRESHOLD,
                "group": group_id,
                "group_best": s.path == best.path,
                "tags": tagger.tag(load_rgb(s.path)) if tagger else [],
                "decision": "unsorted",  # set in the gallery: keep / reject / unsorted
            })
    return {"version": 1, "folder": str(folder), "photos": photos}


def save_index(folder: Path, index: dict) -> Path:
    out = folder / INDEX_NAME
    out.write_text(json.dumps(index, indent=2), encoding="utf-8")
    return out
