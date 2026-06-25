"""Local cabt match runner.

Loads rulebase/imitation/reinforce case agents from their `main.py` entrypoints
and runs them against each other on the Kaggle `cabt` environment. The native
`cg` engine bundled with `kaggle-environments` is Linux x86-64 only, so this
package is intended to run inside the `backend/docker` linux/amd64 image, not on
macOS hosts.
"""

from __future__ import annotations

from simulate.loader import CaseAgent, load_case_agent
from simulate.runner import MatchResult, run_match, run_series

__all__ = [
    "CaseAgent",
    "MatchResult",
    "load_case_agent",
    "run_match",
    "run_series",
]
