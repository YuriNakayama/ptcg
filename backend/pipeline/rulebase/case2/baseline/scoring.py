"""Pure heuristic helpers for the Dragapult ex agent.

These depend only on the *fields* of the cg.api objects, never on `cg.api`
itself, so they are unit-testable with lightweight stand-ins. Logic is preserved
verbatim from the original case2/main.py.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from cg.api import CardData, Pokemon

_LEGACY_ENERGY = 12
_LILLIES_PEARL = 1172
_MUNKIDORI = 112
# Noctowl, Fan Rotom, Archaludon ex, Meowth ex.
_LOW_VALUE_TARGETS = (173, 174, 190, 1071)
# Mist Energy, Rock Fighting Energy (block Phantom Dive damage counters).
_DAMAGE_COUNTER_BLOCK_ENERGY = (11, 20)


def no_damage_dex(id: int) -> bool:
    """Whether the defending Pokémon is innately immune to Dragapult ex's hit."""
    # Drednaw, Milotic ex, Sylveon, Crustle
    return id == 158 or id == 207 or id == 330 or id == 345


def no_damage_counter(pokemon: Pokemon) -> bool:
    """Whether a target blocks Phantom Dive's 6 bench damage counters."""
    # Poltchageist, Empoleon ex, Skeledirge, Milotic ex, Misty's Magikarp,
    # Antique Cover Fossil
    if (
        pokemon.id == 28
        or pokemon.id == 199
        or pokemon.id == 203
        or pokemon.id == 207
        or pokemon.id == 362
        or pokemon.id == 1136
    ):
        return True
    for card in pokemon.energyCards:
        if card.id in _DAMAGE_COUNTER_BLOCK_ENERGY:
            return True
    return False


def prize_count(
    pokemon: Pokemon, is_attack_damage: bool, card_table: dict[int, CardData]
) -> int:
    """How many Prize cards a Pokémon yields when Knocked Out, with modifiers."""
    data = card_table[pokemon.id]
    count: int = 3 if data.megaEx else 2 if data.ex else 1
    if is_attack_damage:
        for card in pokemon.energyCards:
            if card.id == _LEGACY_ENERGY:
                count -= 1
        for card in pokemon.tools:
            if card.id == _LILLIES_PEARL and "Lillie" in data.name:
                count -= 1
    return max(0, count)


def pokemon_score(
    pokemon: Pokemon, is_attack_damage: bool, card_table: dict[int, CardData]
) -> int:
    """Heuristic value of targeting a specific opposing Pokémon."""
    data = card_table[pokemon.id]
    score: int = prize_count(pokemon, is_attack_damage, card_table) * 1000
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
