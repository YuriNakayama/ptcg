"""Snapshot write helper shared by per-case `evaluation/snapshot_update.py`.

Each case computes its own `agent(obs)` action for a representative observation,
then calls `write_snapshot` to persist both the observation and the action.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def write_snapshot(
    obs: dict[str, Any],
    action: list[Any],
    obs_out: Path,
    action_out: Path,
) -> None:
    """Write `obs` and `action` JSON files atomically (mkdir parents first)."""
    obs_out.parent.mkdir(parents=True, exist_ok=True)
    obs_out.write_text(json.dumps(obs), encoding="utf-8")
    action_out.parent.mkdir(parents=True, exist_ok=True)
    action_out.write_text(json.dumps(action), encoding="utf-8")
