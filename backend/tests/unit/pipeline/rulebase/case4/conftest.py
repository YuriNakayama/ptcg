"""Fixtures for case4 scoring unit tests (see `_fakes.py` for the stand-ins)."""

from __future__ import annotations

import pytest

from tests.unit.pipeline.rulebase.case4._fakes import (
    CardDataFactory,
    FakeCardData,
    PokemonFactory,
    make_pokemon,
)


@pytest.fixture
def pokemon() -> PokemonFactory:
    """Factory fixture returning `make_pokemon` for building test Pokémon."""
    return make_pokemon


@pytest.fixture
def card_data() -> CardDataFactory:
    """Factory fixture for building per-card metadata (FakeCardData)."""
    return FakeCardData
