"""Agent registry and version resolution.

Maps short names to importable agent callables. Keeps the evaluation
framework decoupled from concrete agent modules.
"""

from __future__ import annotations

import importlib
import subprocess
from functools import lru_cache
from typing import Any, Callable

AgentCallable = Callable[..., Any]

# Each rulebase case is a flat Kaggle entrypoint: `caseN/main.py` exposes
# `agent(obs_dict) -> list[int]` at top level (it also reads `caseN/deck.csv`).
# `baseline_vN` keeps the short alias used by the evaluation/report code.
AGENT_REGISTRY: dict[str, str] = {
    "baseline_v1": "pipeline.rulebase.case1.main:agent",
    "baseline_v2": "pipeline.rulebase.case2.main:agent",
    "baseline_v3": "pipeline.rulebase.case3.main:agent",
    "baseline_v4": "pipeline.rulebase.case4.main:agent",
    "baseline_v5": "pipeline.rulebase.case5.main:agent",
    "case1": "pipeline.rulebase.case1.main:agent",
    "case2": "pipeline.rulebase.case2.main:agent",
    "case3": "pipeline.rulebase.case3.main:agent",
    "case4": "pipeline.rulebase.case4.main:agent",
    "case5": "pipeline.rulebase.case5.main:agent",
    # cabt built-in reference agents (defined in the env, resolved by name string).
    "random": "random",
    "first": "first",
}


def list_agents() -> list[str]:
    return sorted(AGENT_REGISTRY.keys())


def resolve(name: str) -> AgentCallable | str:
    """Return a callable or a the local simulator built-in name string."""
    if name not in AGENT_REGISTRY:
        raise KeyError(f"unknown agent: {name!r} (known: {list_agents()})")
    target = AGENT_REGISTRY[name]
    if ":" not in target:
        return target
    module_path, attr = target.split(":", 1)
    module = importlib.import_module(module_path)
    return getattr(module, attr)  # type: ignore[no-any-return]


@lru_cache(maxsize=1)
def agent_version(name: str | None = None) -> str:
    """Short git SHA of the working tree, or '' if git is unavailable."""
    del name
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            timeout=2.0,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return ""
    if result.returncode != 0:
        return ""
    return result.stdout.strip()
