from pathlib import Path

import imagehash

from photo_sorter.analysis import PhotoStats
from photo_sorter.grouping import group_similar


def _stat(name: str, bits: str) -> PhotoStats:
    h = imagehash.hex_to_hash(f"{int(bits, 2):016x}")
    return PhotoStats(path=Path(name), sharpness=1.0, phash=h)


def test_near_duplicates_group_together():
    a = _stat("a.jpg", "0" * 64)
    b = _stat("b.jpg", "0" * 63 + "1")  # 1 bit apart
    c = _stat("c.jpg", "1" * 64)        # far away
    groups = group_similar([a, b, c], max_distance=8)
    sizes = sorted(len(g) for g in groups)
    assert sizes == [1, 2]
