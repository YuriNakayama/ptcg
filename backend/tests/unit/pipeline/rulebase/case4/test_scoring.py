"""Unit tests for case4's pure helpers (prize_count, special-defense energies).

Run on macOS without the native cg engine via lightweight fakes (see _fakes.py).
Expected values are derived from the original case4/main.py logic.
"""

from __future__ import annotations

from pipeline.rulebase.case4.baseline import scoring
from pipeline.rulebase.case4.baseline.cards import Mist_Energy, Rock_Fighting_Energy
from tests.unit.pipeline.rulebase.case4._fakes import CardDataFactory, PokemonFactory

LEGACY_ENERGY = 12
LILLIES_PEARL = 1172


# --- prize_count ---------------------------------------------------------


def test_prize_count_regular_is_one(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Abra")}
    assert scoring.prize_count(pokemon(1), table) == 1


def test_prize_count_ex_is_two(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Fezandipiti ex", ex=True)}
    assert scoring.prize_count(pokemon(1), table) == 2


def test_prize_count_mega_ex_is_three(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Mega X", megaEx=True)}
    assert scoring.prize_count(pokemon(1), table) == 3


def test_prize_count_legacy_energy_reduces(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="X ex", ex=True)}
    assert scoring.prize_count(pokemon(1, energy_cards=[LEGACY_ENERGY]), table) == 1


def test_prize_count_lillies_pearl_only_lillie(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    lillie = {1: card_data(name="Lillie's X ex", ex=True)}
    assert scoring.prize_count(pokemon(1, tools=[LILLIES_PEARL]), lillie) == 1
    other = {2: card_data(name="Pikachu ex", ex=True)}
    assert scoring.prize_count(pokemon(2, tools=[LILLIES_PEARL]), other) == 2


def test_prize_count_never_negative(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="X")}
    pkmn = pokemon(1, energy_cards=[LEGACY_ENERGY, LEGACY_ENERGY])
    assert scoring.prize_count(pkmn, table) == 0


# --- count_special_defense_energies --------------------------------------


def test_count_special_defense_energies(pokemon: PokemonFactory) -> None:
    assert scoring.count_special_defense_energies(pokemon(1)) == 0
    pkmn = pokemon(1, energy_cards=[Mist_Energy, Rock_Fighting_Energy, 5])
    assert scoring.count_special_defense_energies(pkmn) == 2
