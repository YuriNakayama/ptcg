"""Fixtures for case1 scoring unit tests.

The fake card/Pokemon stand-ins live in `_fakes.py` (see the note there on why
the real cg.api types can't be imported on macOS). This module just exposes them
as factory fixtures.
"""

from __future__ import annotations

import pytest

from tests.unit.pipeline.rulebase.case1._fakes import (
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
