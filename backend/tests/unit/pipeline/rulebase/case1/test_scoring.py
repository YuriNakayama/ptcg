"""Unit tests for case1's pure scoring helpers.

These exercise `prize_count` / `pokemon_score` / `energy_score` in isolation
with hand-built fake cards (see conftest.py), so they run on macOS without the
native cg engine. Expected values are derived directly from the original
case1/main.py logic — these lock in the behavior the refactor must preserve.
"""

from __future__ import annotations

from pipeline.rulebase.case1.baseline import scoring
from pipeline.rulebase.case1.baseline.cards import (
    Hariyama,
    Lunatone,
    Makuhita,
    Mega_Lucario_ex,
    Riolu,
    Solrock,
)
from tests.unit.pipeline.rulebase.case1._fakes import CardDataFactory, PokemonFactory

# Card IDs used only in tests (not part of case1's own decklist constants).
LEGACY_ENERGY = 12
LILLIES_PEARL = 1172
NOCTOWL = 173
MUNKIDORI = 112


# --- prize_count ---------------------------------------------------------


def test_prize_count_regular_is_one(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Pikachu")}
    assert scoring.prize_count(pokemon(1), table) == 1


def test_prize_count_ex_is_two(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Latias ex", ex=True)}
    assert scoring.prize_count(pokemon(1), table) == 2


def test_prize_count_mega_ex_is_three(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Mega Lucario ex", megaEx=True)}
    assert scoring.prize_count(pokemon(1), table) == 3


def test_prize_count_legacy_energy_reduces_by_one(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Latias ex", ex=True)}
    pkmn = pokemon(1, energy_cards=[LEGACY_ENERGY])
    assert scoring.prize_count(pkmn, table) == 1


def test_prize_count_lillies_pearl_reduces_only_lillie_named(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Lillie's something", ex=True)}
    pkmn = pokemon(1, tools=[LILLIES_PEARL])
    assert scoring.prize_count(pkmn, table) == 1
    # Same tool on a non-Lillie card has no effect.
    table2 = {2: card_data(name="Pikachu ex", ex=True)}
    assert scoring.prize_count(pokemon(2, tools=[LILLIES_PEARL]), table2) == 2


def test_prize_count_never_negative(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Pikachu")}
    pkmn = pokemon(1, energy_cards=[LEGACY_ENERGY, LEGACY_ENERGY])
    assert scoring.prize_count(pkmn, table) == 0


# --- pokemon_score -------------------------------------------------------


def test_pokemon_score_base_is_prize_times_1000_plus_hp(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Pikachu")}
    # prize 1 -> 1000, + hp 60
    assert scoring.pokemon_score(pokemon(1, hp=60), table) == 1060


def test_pokemon_score_adds_energy_and_tools(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {1: card_data(name="Pikachu")}
    pkmn = pokemon(1, hp=70, energies=2, tools=[999])
    # 1000 + 2*150 + 1*100 + 70
    assert scoring.pokemon_score(pkmn, table) == 1000 + 300 + 100 + 70


def test_pokemon_score_stage_bonuses(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    s2 = {1: card_data(name="S2", stage2=True)}
    s1 = {2: card_data(name="S1", stage1=True)}
    assert scoring.pokemon_score(pokemon(1, hp=100), s2) == 1000 + 250 + 100
    assert scoring.pokemon_score(pokemon(2, hp=100), s1) == 1000 + 130 + 100


def test_pokemon_score_low_value_targets_penalized(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {NOCTOWL: card_data(name="Noctowl")}
    # 1000 + hp 0 - 200
    assert scoring.pokemon_score(pokemon(NOCTOWL, hp=0), table) == 800


def test_pokemon_score_munkidori_bonus_only_with_energy(
    pokemon: PokemonFactory, card_data: CardDataFactory
) -> None:
    table = {MUNKIDORI: card_data(name="Munkidori")}
    assert scoring.pokemon_score(pokemon(MUNKIDORI, hp=0, energies=0), table) == 1000
    # +1 energy adds 150 (energy) + 300 (munkidori bonus)
    assert scoring.pokemon_score(pokemon(MUNKIDORI, hp=0, energies=1), table) == 1450


# --- energy_score --------------------------------------------------------


def test_energy_score_base_active_bonus(pokemon: PokemonFactory) -> None:
    # A neutral Pokémon id with no special handling: base 8000 (+10 if active).
    assert (
        scoring.energy_score(
            pokemon(99999), active=False, attacker1=False, attacker2=False
        )
        == 8000
    )
    assert (
        scoring.energy_score(
            pokemon(99999), active=True, attacker1=False, attacker2=False
        )
        == 8010
    )


def test_energy_score_lucario_wants_two_energy(pokemon: PokemonFactory) -> None:
    # Mega Lucario ex with <2 energy: +1 (id) +100 (needs energy).
    low = scoring.energy_score(
        pokemon(Mega_Lucario_ex, energies=1),
        active=False,
        attacker1=False,
        attacker2=False,
    )
    assert low == 8000 + 1 + 100
    # Already an attacker1 -> -50 penalty.
    pen = scoring.energy_score(
        pokemon(Mega_Lucario_ex, energies=1),
        active=False,
        attacker1=True,
        attacker2=False,
    )
    assert pen == 8000 + 1 + 100 - 50


def test_energy_score_hariyama_wants_three_energy(pokemon: PokemonFactory) -> None:
    val = scoring.energy_score(
        pokemon(Hariyama, energies=2), active=False, attacker1=False, attacker2=False
    )
    # +1 (Hariyama id bonus) +100 (needs energy, <3)
    assert val == 8000 + 1 + 100


def test_energy_score_riolu_no_id_bonus(pokemon: PokemonFactory) -> None:
    val = scoring.energy_score(
        pokemon(Riolu, energies=0), active=False, attacker1=False, attacker2=False
    )
    # Riolu: no +1 id bonus, +100 needs energy
    assert val == 8000 + 100


def test_energy_score_solrock_and_lunatone_penalties(pokemon: PokemonFactory) -> None:
    # Solrock with no energy: +20; with energy already: -100.
    assert (
        scoring.energy_score(
            pokemon(Solrock, energies=0), active=False, attacker1=False, attacker2=False
        )
        == 8020
    )
    assert (
        scoring.energy_score(
            pokemon(Solrock, energies=1), active=False, attacker1=False, attacker2=False
        )
        == 7900
    )
    # Lunatone: flat -100.
    assert (
        scoring.energy_score(
            pokemon(Lunatone, energies=0),
            active=False,
            attacker1=False,
            attacker2=False,
        )
        == 7900
    )


def test_energy_score_makuhita_attacker2_penalty(pokemon: PokemonFactory) -> None:
    base = scoring.energy_score(
        pokemon(Makuhita, energies=2), active=False, attacker1=False, attacker2=False
    )
    assert base == 8000 + 100  # <3 energy
    pen = scoring.energy_score(
        pokemon(Makuhita, energies=2), active=False, attacker1=False, attacker2=True
    )
    assert pen == 8000 + 100 - 50
