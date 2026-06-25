"""Load the 60-card deck list from deck.csv.

`deck.csv` lives next to the case's `main.py`. On the Kaggle runtime the file is
extracted to the working directory (or `/kaggle_simulations/agent/`); locally it
is resolved relative to the case directory. Loading is lazy and cached so the
file is read only once, on first use, not at import time.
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
    # Fall back to the file shipped alongside this module.
    return str(Path(__file__).resolve().parent.parent / file_path)


def load_deck() -> list[int]:
    """Return the 60 card IDs of the deck, reading deck.csv once and caching."""
    global _deck
    if _deck is None:
        with open(_resolve_deck_path(), encoding="utf-8") as file:
            csv = file.read().split("\n")
        _deck = [int(csv[i]) for i in range(_DECK_SIZE)]
    return _deck
