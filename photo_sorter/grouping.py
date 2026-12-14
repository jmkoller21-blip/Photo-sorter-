"""Group near-duplicate and burst shots by perceptual-hash distance."""
from __future__ import annotations

from .analysis import PhotoStats


def group_similar(stats: list[PhotoStats], max_distance: int = 8) -> list[list[PhotoStats]]:
    """Single-link grouping: photos within max_distance Hamming bits share a group.

    Input order is kept inside each group. Groups of size 1 are returned too.
    """
    parent = list(range(len(stats)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i in range(len(stats)):
        for j in range(i + 1, len(stats)):
            if stats[i].phash - stats[j].phash <= max_distance:
                parent[find(i)] = find(j)

    buckets: dict[int, list[PhotoStats]] = {}
    for i, s in enumerate(stats):
        buckets.setdefault(find(i), []).append(s)
    return list(buckets.values())
