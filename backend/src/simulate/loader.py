"""Load a case `main.py` as an isolated agent callable.

Each case `main.py` is module-level stateful: it reads `deck.csv` at import
time (relative to the process CWD) and keeps per-match globals (`plan`,
`pre_turn`, ...). To run case A vs case B in one process we therefore import
each `main.py` under a unique module name while temporarily `chdir`-ing into
its directory so the relative `deck.csv` resolves, and we re-import a fresh copy
per match so global state never leaks between games.
"""

from __future__ import annotations

import importlib.util
import os
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

AgentCallable = Callable[[dict[str, Any]], list[int]]

_load_counter = 0


@dataclass(frozen=True)
class CaseAgent:
    """A loaded case agent plus the identity used to label match results."""

    name: str
    case_dir: Path
    agent: AgentCallable


def _resolve_case_dir(case: str | Path) -> Path:
    """Resolve `case` to a directory containing `main.py` and `deck.csv`.

    Accepts an explicit path, or a short `family/caseN` / `caseN` reference
    resolved under `pipeline/`.
    """
    p = Path(case)
    candidates = [p]
    if not p.is_absolute():
        candidates += [Path("pipeline") / p, Path("pipeline") / "rulebase" / p]
    for c in candidates:
        if (c / "main.py").is_file():
            return c.resolve()
    raise FileNotFoundError(f"no main.py found for case {case!r} (tried {candidates})")


def load_case_agent(case: str | Path, *, name: str | None = None) -> CaseAgent:
    """Import a case `main.py` as a fresh, isolated module and return its agent.

    `name` defaults to the case directory name (e.g. `case1`). Call once per
    match to guarantee no shared global state between games.
    """
    global _load_counter
    case_dir = _resolve_case_dir(case)
    main_py = case_dir / "main.py"
    if not (case_dir / "deck.csv").is_file():
        raise FileNotFoundError(f"deck.csv missing in {case_dir}")

    _load_counter += 1
    module_name = f"_case_agent_{_load_counter}"
    spec = importlib.util.spec_from_file_location(module_name, main_py)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot build import spec for {main_py}")
    module = importlib.util.module_from_spec(spec)

    cwd = Path.cwd()
    try:
        os.chdir(case_dir)  # so the agent's `open("deck.csv")` at import resolves
        spec.loader.exec_module(module)
    finally:
        os.chdir(cwd)

    agent: Any = getattr(module, "agent", None)
    if not callable(agent):
        raise AttributeError(f"{main_py} does not expose a callable `agent`")
    return CaseAgent(name=name or case_dir.name, case_dir=case_dir, agent=agent)
