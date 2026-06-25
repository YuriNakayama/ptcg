"""Pure helper functions for the Alakazam agent.

These depend only on the *fields* of the cg.api objects, never on `cg.api`
itself, so they are unit-testable with lightweight stand-ins. Logic is preserved
verbatim from the original case4/main.py.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .cards import Mist_Energy, Rock_Fighting_Energy

if TYPE_CHECKING:
    from cg.api import CardData, Pokemon

_LEGACY_ENERGY = 12
_LILLIES_PEARL = 1172


def prize_count(pokemon: Pokemon, card_table: dict[int, CardData]) -> int:
    """How many Prize cards a Pokémon yields when Knocked Out, with modifiers."""
    data = card_table[pokemon.id]
    count: int = 3 if data.megaEx else 2 if data.ex else 1
    for card in pokemon.energyCards:
        if card.id == _LEGACY_ENERGY:
            count -= 1
    for card in pokemon.tools:
        if card.id == _LILLIES_PEARL and "Lillie" in data.name:
            count -= 1
    return max(0, count)


def count_special_defense_energies(pokemon: Pokemon) -> int:
    """Count Mist / Rock(Fighting) energies attached (block / reduce damage)."""
    cnt = 0
    for ec in pokemon.energyCards:
        if ec.id == Mist_Energy or ec.id == Rock_Fighting_Energy:
            cnt += 1
    return cnt
