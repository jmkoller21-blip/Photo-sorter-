"""Command line entry point: python -m photo_sorter analyze <folder>."""
from __future__ import annotations

import argparse
from pathlib import Path

from .index import build_index, save_index


def main() -> None:
    parser = argparse.ArgumentParser(prog="photo_sorter")
    sub = parser.add_subparsers(dest="command", required=True)
    analyze = sub.add_parser("analyze", help="scan a shoot folder and write the index")
    analyze.add_argument("folder", type=Path)
    args = parser.parse_args()

    if args.command == "analyze":
        folder = args.folder.expanduser().resolve()
        index = build_index(folder)
        out = save_index(folder, index)
        groups = len({p["group"] for p in index["photos"]})
        blurry = sum(p["blurry"] for p in index["photos"])
        print(f"{len(index['photos'])} photos, {groups} groups, {blurry} flagged blurry")
        print(f"index written to {out}")


if __name__ == "__main__":
    main()
