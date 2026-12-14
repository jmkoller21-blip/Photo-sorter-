"""Turn reviewed decisions into sorted folders.

Files are COPIED into Keep/ and Reject/ subfolders. Originals are never moved,
modified, or deleted, so a mistake can always be undone by deleting the copies.
"""
from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from .index import INDEX_NAME

DECISIONS = ("keep", "reject", "unsorted")
FOLDER_FOR = {"keep": "Keep", "reject": "Reject"}


@dataclass
class Plan:
    copies: list[tuple[Path, Path]] = field(default_factory=list)
    counts: dict[str, int] = field(default_factory=lambda: {d: 0 for d in DECISIONS})

    def summary(self) -> str:
        lines = [f"Keep: {self.counts['keep']} photos -> Keep/",
                 f"Reject: {self.counts['reject']} photos -> Reject/",
                 f"Unsorted: {self.counts['unsorted']} photos (left where they are)"]
        return "\n".join(lines)


def load_index(folder: Path) -> dict:
    return json.loads((folder / INDEX_NAME).read_text(encoding="utf-8"))


def save_index(folder: Path, index: dict) -> None:
    (folder / INDEX_NAME).write_text(json.dumps(index, indent=2), encoding="utf-8")


def set_decision(index: dict, file_name: str, decision: str) -> None:
    if decision not in DECISIONS:
        raise ValueError(f"unknown decision: {decision}")
    for photo in index["photos"]:
        if photo["file"] == file_name:
            photo["decision"] = decision
            return
    raise KeyError(file_name)


def build_plan(folder: Path, index: dict) -> Plan:
    plan = Plan()
    for photo in index["photos"]:
        decision = photo.get("decision", "unsorted")
        plan.counts[decision] += 1
        if decision in FOLDER_FOR:
            plan.copies.append((folder / photo["file"],
                                folder / FOLDER_FOR[decision] / photo["file"]))
    return plan


def apply_plan(plan: Plan) -> int:
    """Copy files as planned. Existing destinations are skipped, never overwritten."""
    done = 0
    for src, dst in plan.copies:
        if dst.exists():
            continue
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(src, dst)
        done += 1
    return done
