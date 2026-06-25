"""Lightweight stand-ins for cg.api dataclasses used by case4 scoring tests.

Importing the real `cg.api` loads `libcg.so` (a Linux x86-64 ELF) at import
time, which fails on macOS. The pure helpers only read a handful of fields, so
these stubs expose exactly those fields.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass
class FakeCard:
    """Stand-in for cg.api.Card (only `.id` is read)."""

    id: int


@dataclass
class FakeCardData:
    """Stand-in for cg.api.CardData — the per-card metadata table value."""

    name: str = ""
    megaEx: bool = False
    ex: bool = False


@dataclass
class FakePokemon:
    """Stand-in for cg.api.Pokemon — only the fields the helpers read."""

    id: int
    energyCards: list[FakeCard] = field(default_factory=list)
    tools: list[FakeCard] = field(default_factory=list)


def make_pokemon(
    card_id: int,
    *,
    energy_cards: list[int] | None = None,
    tools: list[int] | None = None,
) -> FakePokemon:
    """Build a FakePokemon with optional energy-cards and tools (by ID)."""
    return FakePokemon(
        id=card_id,
        energyCards=[FakeCard(i) for i in (energy_cards or [])],
        tools=[FakeCard(i) for i in (tools or [])],
    )


PokemonFactory = Callable[..., FakePokemon]
CardDataFactory = Callable[..., FakeCardData]
