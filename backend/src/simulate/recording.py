"""Record (obs_dict, action) pairs from a case agent during real cabt matches.

Used to capture the *current* behavior of a case before refactoring, so a
characterization (golden) test can assert the refactored agent returns the
identical action for every recorded observation.

The native `cg` engine is Linux x86-64 only, so recording must run inside the
linux/amd64 container (see backend/docker/README.md), via the simulate CLI:

    dev/simulate record case1 --opponents case1 case2 case3 \
        --max-records 400 --out tests/unit/pipeline/rulebase/case1/snapshots

It re-loads a fresh agent per match (so per-turn module globals reset exactly as
in real play), wraps that match's `agent` callable to log each call, and runs
one match per opponent. Records are written to `<case>_golden.jsonl`, one JSON
object per line: {"call": i, "obs": <obs_dict>, "action": [<int>, ...]}.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from simulate.loader import CaseAgent, load_case_agent
from simulate.runner import run_match

logger = logging.getLogger(__name__)


def _wrap_recording(case: CaseAgent, sink: list[dict[str, object]]) -> CaseAgent:
    """Return a copy of `case` whose agent logs every (obs, action) call."""
    inner = case.agent

    def recording_agent(obs_dict: dict[str, object]) -> list[int]:
        action: list[int] = inner(obs_dict)
        sink.append({"obs": obs_dict, "action": list(action)})
        return action

    return CaseAgent(name=case.name, case_dir=case.case_dir, agent=recording_agent)


def record(
    case: str,
    opponents: list[str],
    *,
    max_records: int,
    out_dir: Path,
) -> Path:
    records: list[dict[str, object]] = []
    for opp in opponents:
        if len(records) >= max_records:
            break
        subject = _wrap_recording(load_case_agent(case, name="subject"), records)
        opponent = load_case_agent(opp, name=f"opp_{opp}")
        logger.info("recording %s vs %s ...", case, opp)
        run_match(subject, opponent)
        logger.info("  %d records so far", len(records))

    records = records[:max_records]
    for i, rec in enumerate(records):
        rec["call"] = i

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{Path(case).name}_golden.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for rec in records:
            row = {"call": rec["call"], "obs": rec["obs"], "action": rec["action"]}
            f.write(json.dumps(row) + "\n")
    logger.info("wrote %d records to %s", len(records), out_path)
    return out_path
