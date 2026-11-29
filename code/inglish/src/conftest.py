"""Put src/ on sys.path so `docgen`, `podgen` and `shared` import the same way from the repo root as from src/."""

import sys
from pathlib import Path

_SRC = str(Path(__file__).parent)
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
