"""Lightweight stand-ins for cg.api dataclasses used by case1 scoring tests.

Importing the real `cg.api` loads `libcg.so` (a Linux x86-64 ELF) at import
time, which fails on macOS. The pure scoring functions only read a handful of
fields, so these stubs expose exactly those fields and nothing else. Kept in a
plain module (not conftest) so both conftest fixtures and the test module can
import the types and factory aliases.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class FakeCard:
    """Stand-in for cg.api.Card (only `.id` is read by scoring)."""

    id: int


@dataclass
class FakeCardData:
    """Stand-in for cg.api.CardData — the per-card metadata table value."""

    name: str = ""
    megaEx: bool = False
    ex: bool = False
    stage1: bool = False
    stage2: bool = False


@dataclass
class FakePokemon:
    """Stand-in for cg.api.Pokemon — only the fields scoring reads."""

    id: int
    hp: int = 0
    energies: list[int] = field(default_factory=list)
    energyCards: list[FakeCard] = field(default_factory=list)
    tools: list[FakeCard] = field(default_factory=list)


def make_pokemon(
    card_id: int,
    *,
    hp: int = 0,
    energies: int = 0,
    energy_cards: list[int] | None = None,
    tools: list[int] | None = None,
) -> FakePokemon:
    """Build a FakePokemon with `energies` energy-units and optional cards/tools."""
    return FakePokemon(
        id=card_id,
        hp=hp,
        energies=[6] * energies,  # 6 = FIGHTING; only the count matters to scoring
        energyCards=[FakeCard(i) for i in (energy_cards or [])],
        tools=[FakeCard(i) for i in (tools or [])],
    )


PokemonFactory = Callable[..., FakePokemon]
CardDataFactory = Callable[..., FakeCardData]
