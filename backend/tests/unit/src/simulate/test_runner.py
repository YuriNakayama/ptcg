"""Unit tests for simulate runner/CLI pure logic (no engine required)."""

from __future__ import annotations

from simulate.cli import _tally
from simulate.runner import MatchResult, _winner


def test_winner_picks_higher_reward() -> None:
    assert _winner("a", "b", 1.0, -1.0) == "a"
    assert _winner("a", "b", -1.0, 1.0) == "b"


def test_winner_returns_none_on_draw() -> None:
    assert _winner("a", "b", 0.0, 0.0) is None


def test_tally_counts_wins_losses_draws() -> None:
    results = [
        MatchResult("a", "b", 1.0, -1.0, "a"),
        MatchResult("b", "a", 1.0, -1.0, "b"),
        MatchResult("a", "b", 0.0, 0.0, None),
    ]
    stats = _tally(results)
    assert stats["a"] == {"wins": 1, "losses": 1, "draws": 1}
    assert stats["b"] == {"wins": 1, "losses": 1, "draws": 1}
