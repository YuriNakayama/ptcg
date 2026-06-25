"""Load the 60-card deck list from deck.csv (lazy, cached).

`deck.csv` sits next to the case's `main.py`. On Kaggle it is extracted to the
working directory (or `/kaggle_simulations/agent/`); locally it resolves relative
to the case directory. Read once, on first use, not at import time.
"""

from __future__ import annotations

import os
from pathlib import Path

_DECK_SIZE = 60
_deck: list[int] | None = None


def _resolve_deck_path() -> str:
    file_path = "deck.csv"
    if os.path.exists(file_path):
        return file_path
    kaggle_path = "/kaggle_simulations/agent/" + file_path
    if os.path.exists(kaggle_path):
        return kaggle_path
    return str(Path(__file__).resolve().parent.parent / file_path)


def load_deck() -> list[int]:
    """Return the 60 card IDs of the deck, reading deck.csv once and caching."""
    global _deck
    if _deck is None:
        with open(_resolve_deck_path(), encoding="utf-8") as file:
            csv = file.read().split("\n")
        _deck = [int(csv[i]) for i in range(_DECK_SIZE)]
    return _deck
