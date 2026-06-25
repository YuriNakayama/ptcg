"""Characterization test: the refactored case1 agent must reproduce, action for
action, what the original monolithic main.py returned.

Golden records (obs_dict + returned action) were captured from the pre-refactor
agent during real cabt matches via `dev/simulate record`. Replaying every
recorded observation through the new `agent()` must yield the identical action.

This imports `cg.api` (via the agent), which loads the native `libcg.so`, so it
only runs inside the linux/amd64 container — hence its placement under e2e.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import cast

import pytest

GOLDEN = (
    Path(__file__).resolve().parents[4]
    / "unit"
    / "pipeline"
    / "rulebase"
    / "case1"
    / "snapshots"
    / "case1_golden.jsonl"
)


def _load_golden() -> list[dict[str, object]]:
    if not GOLDEN.is_file():
        return []
    return [
        json.loads(line) for line in GOLDEN.read_text().splitlines() if line.strip()
    ]


@pytest.mark.skipif(not GOLDEN.is_file(), reason="golden snapshot not recorded")
def test_refactored_agent_matches_golden() -> None:
    from pipeline.rulebase.case1.baseline.agent import agent

    records = _load_golden()
    assert records, "golden snapshot is empty"

    mismatches: list[str] = []
    for rec in records:
        obs = cast("dict[str, object]", rec["obs"])
        expected = cast("list[int]", rec["action"])
        got = agent(obs)
        if list(got) != list(expected):
            mismatches.append(
                f"call {rec['call']}: got {list(got)} != expected {list(expected)}"
            )

    assert not mismatches, (
        f"{len(mismatches)}/{len(records)} actions diverged from golden:\n"
        + "\n".join(mismatches[:20])
    )
