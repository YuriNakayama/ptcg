"""Plot cumulative win-rate vs match count and estimate convergence.

Reads a match JSONL (from `python -m simulate match ... --jsonl`) and:
  - computes the cumulative win-rate of player A (first case) after each match,
  - draws it with the binomial 95% CI band (Wald) shrinking as N grows,
  - estimates the convergence point N* two ways:
      (1) SE threshold: smallest N where SE = sqrt(p(1-p)/N) <= --se-thresh,
      (2) settling band: smallest N after which the cumulative rate stays
          within +/- --band of the final rate for all remaining matches.

Usage (Mac venv, no engine needed):
  .venv/bin/python scripts/analyze_convergence.py \
      data/output/simulate/case1_vs_case2_n200.jsonl --out data/output/simulate/conv.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def load_outcomes(path: Path) -> tuple[str, str, np.ndarray]:
    """Return (name_a, name_b, wins_a) where wins_a[i] is 1 if A won match i.

    Draws are recorded as 0.5 so the cumulative mean is the win-rate with draws
    split evenly (standard for ELO-style scoring).
    """
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    name_a = rows[0]["player0"] if rows[0]["player0"] != rows[0]["player1"] else "A"
    # player A is the first case ref; identify it by the name that appears as a
    # non-swapped player0 in match 0.
    name_a = rows[0]["player0"]
    name_b = rows[0]["player1"]
    outcomes = []
    for r in rows:
        if r["winner"] is None:
            outcomes.append(0.5)
        elif r["winner"] == name_a:
            outcomes.append(1.0)
        else:
            outcomes.append(0.0)
    return name_a, name_b, np.array(outcomes, dtype=float)


def cumulative_rate(outcomes: np.ndarray) -> np.ndarray:
    n = np.arange(1, len(outcomes) + 1)
    return np.cumsum(outcomes) / n


def se_convergence(rate: np.ndarray, thresh: float) -> int | None:
    n = np.arange(1, len(rate) + 1)
    se = np.sqrt(np.clip(rate * (1.0 - rate), 1e-9, None) / n)
    below = np.where(se <= thresh)[0]
    return int(below[0] + 1) if below.size else None


def settling_convergence(rate: np.ndarray, band: float) -> int | None:
    final = rate[-1]
    inside = np.abs(rate - final) <= band
    # smallest N such that every match from N..end is inside the band.
    n_total = len(rate)
    for i in range(n_total):
        if inside[i:].all():
            return i + 1
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonl", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--se-thresh", type=float, default=0.05)
    ap.add_argument("--band", type=float, default=0.03)
    args = ap.parse_args()

    name_a, name_b, outcomes = load_outcomes(args.jsonl)
    rate = cumulative_rate(outcomes)
    n = np.arange(1, len(rate) + 1)
    final = rate[-1]

    n_se = se_convergence(rate, args.se_thresh)
    n_settle = settling_convergence(rate, args.band)

    ci = 1.96 * np.sqrt(np.clip(rate * (1.0 - rate), 1e-9, None) / n)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(n, rate, color="#1f77b4", lw=1.8, label=f"{name_a} cumulative win-rate")
    ax.fill_between(
        n, rate - ci, rate + ci, color="#1f77b4", alpha=0.15, label="95% CI (Wald)"
    )
    ax.axhline(
        final, color="#444", ls="--", lw=1, label=f"final = {final:.3f} (n={len(n)})"
    )
    ax.axhline(0.5, color="#aaa", ls=":", lw=1)
    ax.fill_between(n, final - args.band, final + args.band, color="green", alpha=0.07)

    if n_se:
        ax.axvline(
            n_se,
            color="orange",
            ls="-.",
            lw=1.2,
            label=f"SE<= {args.se_thresh:.0%}: n={n_se}",
        )
    if n_settle:
        ax.axvline(
            n_settle,
            color="red",
            ls="-.",
            lw=1.2,
            label=f"settled +/-{args.band:.0%}: n={n_settle}",
        )

    ax.set_xlabel("number of matches")
    ax.set_ylabel(f"win-rate of {name_a} vs {name_b}")
    ax.set_title(f"Cumulative win-rate convergence: {name_a} vs {name_b}")
    ax.set_ylim(0.0, 1.0)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(args.out, dpi=130)

    print(f"matches:            {len(n)}")
    print(f"final win-rate {name_a}: {final:.3f}")
    print(f"SE<={args.se_thresh:.0%} convergence:  n={n_se}")
    print(f"settled +/-{args.band:.0%} convergence: n={n_settle}")
    print(f"plot written: {args.out}")


if __name__ == "__main__":
    main()
