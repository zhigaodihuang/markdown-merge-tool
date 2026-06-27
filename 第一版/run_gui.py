#!/usr/bin/env python3

import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from gui import run
else:
    from .gui import run


if __name__ == "__main__":
    run()
