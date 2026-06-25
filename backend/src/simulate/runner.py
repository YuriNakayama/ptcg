"""Run cabt matches between two case agents and aggregate win-rates.

The native `cg` engine is Linux x86-64 only; import of `kaggle_environments`'s
cabt env fails on macOS. Run this inside the linux/amd64 container.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from simulate.loader import CaseAgent, load_case_agent

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MatchResult:
    """Outcome of one cabt match. `winner` is the agent name, or None on draw."""

    player0: str
    player1: str
    reward0: float
    reward1: float
    winner: str | None


def _make_cabt() -> Any:
    # Imported lazily so the module is importable on hosts without the engine.
    from kaggle_environments import make

    return make("cabt", debug=True)


def _winner(p0: str, p1: str, r0: float, r1: float) -> str | None:
    if r0 > r1:
        return p0
    if r1 > r0:
        return p1
    return None


def run_match(agent0: CaseAgent, agent1: CaseAgent) -> MatchResult:
    """Run a single cabt match. Player 0 / player 1 are seat-fixed."""
    env = _make_cabt()
    env.run([agent0.agent, agent1.agent])
    s0, s1 = env.state[0], env.state[1]
    r0 = float(s0.get("reward") or 0)
    r1 = float(s1.get("reward") or 0)
    return MatchResult(
        player0=agent0.name,
        player1=agent1.name,
        reward0=r0,
        reward1=r1,
        winner=_winner(agent0.name, agent1.name, r0, r1),
    )


def run_series(
    case_a: str,
    case_b: str,
    *,
    n: int,
    swap_seats: bool = True,
) -> list[MatchResult]:
    """Run `n` matches of case_a vs case_b.

    Agents are re-loaded each match so module-level state never leaks between
    games. With `swap_seats`, even-indexed matches put A in seat 0 and odd ones
    put A in seat 1, to cancel any first/second-player advantage.
    """
    name_a, name_b = _case_name(case_a), _case_name(case_b)
    if name_a == name_b:
        name_a, name_b = f"{name_a}#0", f"{name_b}#1"
    results: list[MatchResult] = []
    for i in range(n):
        a = load_case_agent(case_a, name=name_a)
        b = load_case_agent(case_b, name=name_b)
        if swap_seats and i % 2 == 1:
            results.append(run_match(b, a))
        else:
            results.append(run_match(a, b))
        logger.info("match %d/%d done", i + 1, n)
    return results


def _case_name(case: str) -> str:
    from pathlib import Path

    return Path(case).name
