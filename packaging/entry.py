"""Entry point for the packaged app. Opens the gallery when run without arguments."""
import sys

from photo_sorter.__main__ import main

if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.append("gallery")
    main()
