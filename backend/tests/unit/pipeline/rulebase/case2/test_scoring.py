"""Unit tests for case2's pure helpers (no-damage checks, prize/pokemon score).

Run on macOS without the native cg engine via lightweight fakes (see _fakes.py).
Expected values are derived from the original case2/main.py logic.
"""

from __future__ import annotations

from pipeline.rulebase.case2.baseline import scoring
from tests.unit.pipeline.rulebase.case2._fakes import CardDataFactory, PokemonFactory

LEGACY_ENERGY = 12
LILLIES_PEARL = 1172
MIST_ENERGY = 11
ROCK_FIGHTING_ENERGY = 20
MILOTIC_EX = 207  # both no_damage_dex and no_damage_counter
NOCTOWL = 173
MUNKIDORI = 112


# --- no_damage_dex -------------------------------------------------------


def test_no_damage_dex() -> None:
    assert scoring.no_damage_dex(MILOTIC_EX) is True
    assert scoring.no_damage_dex(158) is True  # Drednaw
    assert scoring.no_damage_dex(999) is False


# --- no_damage_counter ---------------------------------------------------


def test_no_damage_counter_by_id(pokemon: PokemonFactory) -> None:
    assert scoring.no_damage_counter(pokemon(MILOTIC_EX)) is True
    assert scoring.no_damage_counter(pokemon(999)) is False


def test_no_damage_counter_by_energy(pokemon: PokemonFactory) -> None:
    assert scoring.no_damage_counter(pokemon(999, energy_cards=[MIST_ENERGY])) is True
    blocked = pokemon(999, energy_cards=[ROCK_FIGHTING_ENERGY])
    assert scoring.no_damage_counter(blocked) is True
    assert scoring.no_damage_counter(pokemon(999, energy_cards=[5])) is False


# --- prize_count ---------------------------------------------------------


def test_prize_count_base(pokemon: PokemonFactory, card_data: CardDataFactory) -> None:
    assert scoring.prize_count(pokemon(1), False, {1: card_data()}) == 1
    assert scoring.prize_count(pokemon(1), False, {1: card_data(ex=True)}) == 2
    assert scoring.prize_count(pokemon(1), False, {1: card_data(megaEx=True)}) == 3


def test_prize_count_modifiers_only_when_attack_damage(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="X ex", ex=True)}
    pkmn = pokemon(1, energy_cards=[LEGACY_ENERGY])
    # Legacy Energy only reduces when is_attack_damage=True.
    assert scoring.prize_count(pkmn, False, table) == 2
    assert scoring.prize_count(pkmn, True, table) == 1


def test_prize_count_lillies_pearl(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    lillie = {1: card_data(name="Lillie's X ex", ex=True)}
    assert scoring.prize_count(pokemon(1, tools=[LILLIES_PEARL]), True, lillie) == 1
    other = {2: card_data(name="X ex", ex=True)}
    assert scoring.prize_count(pokemon(2, tools=[LILLIES_PEARL]), True, other) == 2


# --- pokemon_score -------------------------------------------------------


def test_pokemon_score_base(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data()}
    # prize 1 -> 1000, + hp 60
    assert scoring.pokemon_score(pokemon(1, hp=60), False, table) == 1060


def test_pokemon_score_energy_tools_stage(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(stage2=True)}
    pkmn = pokemon(1, hp=70, energies=2, tools=[999])
    # 1000 + 2*150 + 1*100 + 250 (stage2) + 70
    assert scoring.pokemon_score(pkmn, False, table) == 1000 + 300 + 100 + 250 + 70


def test_pokemon_score_low_value_and_munkidori(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    noctowl = {NOCTOWL: card_data()}
    assert scoring.pokemon_score(pokemon(NOCTOWL, hp=0), False, noctowl) == 800
    munk = {MUNKIDORI: card_data()}
    assert scoring.pokemon_score(pokemon(MUNKIDORI, hp=0, energies=1), False, munk) == (
        1000 + 150 + 300
    )
