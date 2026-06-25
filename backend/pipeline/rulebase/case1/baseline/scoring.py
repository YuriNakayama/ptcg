"""Pure heuristic scoring functions for the Mega Lucario ex agent.

These depend only on the *fields* of the cg.api `Pokemon` / `CardData` objects
(`.id`, `.hp`, `.energies`, `.energyCards`, `.tools`, `.megaEx`, `.ex`,
`.stage1`, `.stage2`, `.name`), never on `cg.api` itself, so they are unit-
testable on any host with lightweight stand-ins. Logic is preserved verbatim
from the original case1/main.py.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .cards import (
    Hariyama,
    Lunatone,
    Makuhita,
    Mega_Lucario_ex,
    Riolu,
    Solrock,
)

if TYPE_CHECKING:
    from cg.api import CardData, Pokemon

# Special card IDs referenced by the heuristics.
_LEGACY_ENERGY = 12
_LILLIES_PEARL = 1172
_MUNKIDORI = 112
# Low-value targets: Noctowl, Fan Rotom, Archaludon ex, Meowth ex.
_LOW_VALUE_TARGETS = (173, 174, 190, 1071)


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


def pokemon_score(pokemon: Pokemon, card_table: dict[int, CardData]) -> int:
    """Heuristic value of targeting a specific opposing Pokémon."""
    data = card_table[pokemon.id]
    score: int = prize_count(pokemon, card_table) * 1000
    score += len(pokemon.energies) * 150
    score += len(pokemon.tools) * 100
    if data.stage2:
        score += 250
    elif data.stage1:
        score += 130

    pid = pokemon.id
    if pid in _LOW_VALUE_TARGETS:
        score -= 200
    if pid == _MUNKIDORI and len(pokemon.energies) >= 1:
        score += 300
    score += int(pokemon.hp)
    return score


def energy_score(
    pokemon: Pokemon, active: bool, attacker1: bool, attacker2: bool
) -> int:
    """Priority of attaching energy to a given Pokémon.

    `attacker1` / `attacker2` flag whether a Lucario-line / Hariyama-line
    attacker is already energized this turn (so we deprioritize doubling up).
    """
    energy_count = len(pokemon.energies)
    score = 8000
    if active:
        score += 10
    if pokemon.id == Makuhita or pokemon.id == Hariyama:
        if pokemon.id == Hariyama:
            score += 1
        if energy_count < 3:
            score += 100
        if attacker2:
            score -= 50
    elif pokemon.id == Lunatone:
        score -= 100
    elif pokemon.id == Solrock:
        if energy_count < 1:
            score += 20
        else:
            score -= 100
    elif pokemon.id == Riolu or pokemon.id == Mega_Lucario_ex:
        if pokemon.id == Mega_Lucario_ex:
            score += 1
        if energy_count < 2:
            score += 100
        if attacker1:
            score -= 50
    return score
