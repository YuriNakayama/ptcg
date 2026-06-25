"""Plot cumulative win-rate convergence for simulate match JSONL output.

Two views, both driven from match JSONL produced by `dev/simulate match
--jsonl` / `dev/simulate roundrobin --jsonl-dir`:

  plot_convergence  one pair's cumulative win-rate with the binomial 95% CI band
                    and two convergence estimates (SE threshold + settling band).
  plot_pairs        every `<a>_vs_<b>.jsonl` in a directory as a subplot grid.

Pure matplotlib/numpy — no engine needed, so these run on macOS. Invoked via the
simulate CLI:

    dev/simulate plot-conv  data/output/simulate/case1_vs_case2.jsonl --out conv.png
    dev/simulate plot-pairs data/output/simulate/pairs --out pairs_grid.png
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def load_outcomes(path: Path) -> tuple[str, str, np.ndarray]:
    """Return (name_a, name_b, outcomes) where outcomes[i] is 1/0.5/0 for an
    A-win / draw / A-loss in match i (draws split evenly, ELO-style).
    """
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    name_a, name_b = rows[0]["player0"], rows[0]["player1"]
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
    """Smallest N where SE = sqrt(p(1-p)/N) <= thresh."""
    n = np.arange(1, len(rate) + 1)
    se = np.sqrt(np.clip(rate * (1.0 - rate), 1e-9, None) / n)
    below = np.where(se <= thresh)[0]
    return int(below[0] + 1) if below.size else None


def settling_convergence(rate: np.ndarray, band: float) -> int | None:
    """Smallest N after which the cumulative rate stays within +/- band of the
    final rate for all remaining matches.
    """
    final = rate[-1]
    inside = np.abs(rate - final) <= band
    for i in range(len(rate)):
        if inside[i:].all():
            return i + 1
    return None


def plot_convergence(
    jsonl: Path, out: Path, *, se_thresh: float = 0.05, band: float = 0.03
) -> None:
    name_a, name_b, outcomes = load_outcomes(jsonl)
    rate = cumulative_rate(outcomes)
    n = np.arange(1, len(rate) + 1)
    final = rate[-1]

    n_se = se_convergence(rate, se_thresh)
    n_settle = settling_convergence(rate, band)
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
    ax.fill_between(n, final - band, final + band, color="green", alpha=0.07)

    if n_se:
        ax.axvline(
            n_se,
            color="orange",
            ls="-.",
            lw=1.2,
            label=f"SE<= {se_thresh:.0%}: n={n_se}",
        )
    if n_settle:
        ax.axvline(
            n_settle,
            color="red",
            ls="-.",
            lw=1.2,
            label=f"settled +/-{band:.0%}: n={n_settle}",
        )

    ax.set_xlabel("number of matches")
    ax.set_ylabel(f"win-rate of {name_a} vs {name_b}")
    ax.set_title(f"Cumulative win-rate convergence: {name_a} vs {name_b}")
    ax.set_ylim(0.0, 1.0)
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(out, dpi=130)

    print(f"matches:            {len(n)}")
    print(f"final win-rate {name_a}: {final:.3f}")
    print(f"SE<={se_thresh:.0%} convergence:  n={n_se}")
    print(f"settled +/-{band:.0%} convergence: n={n_settle}")
    print(f"plot written: {out}")


def plot_pairs(pairs_dir: Path, out: Path, *, band: float = 0.03) -> None:
    files = sorted(pairs_dir.glob("*.jsonl"))
    if not files:
        raise SystemExit(f"no .jsonl files in {pairs_dir}")

    ncols = 2 if len(files) <= 4 else 3
    nrows = math.ceil(len(files) / ncols)
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(5.2 * ncols, 3.4 * nrows), squeeze=False
    )

    print(f"{'pair':<22}{'final A':>9}{'settle n*':>12}")
    for idx, path in enumerate(files):
        name_a, name_b, outcomes = load_outcomes(path)
        n = np.arange(1, len(outcomes) + 1)
        rate = cumulative_rate(outcomes)
        ci = 1.96 * np.sqrt(np.clip(rate * (1 - rate), 1e-9, None) / n)
        final = rate[-1]
        nstar = settling_convergence(rate, band)

        ax = axes[idx // ncols][idx % ncols]
        ax.plot(n, rate, color="#1f77b4", lw=1.6)
        ax.fill_between(n, rate - ci, rate + ci, color="#1f77b4", alpha=0.15)
        ax.axhline(final, color="#444", ls="--", lw=0.9)
        ax.axhline(0.5, color="#bbb", ls=":", lw=0.9)
        if nstar:
            ax.axvline(nstar, color="red", ls="-.", lw=1.0)
        ax.set_title(
            f"{name_a} vs {name_b}  (final {final:.2f}, n*={nstar})", fontsize=10
        )
        ax.set_ylim(0, 1)
        ax.set_xlabel("matches")
        ax.set_ylabel(f"{name_a} win-rate")
        ax.grid(True, alpha=0.3)
        print(f"{name_a + ' vs ' + name_b:<22}{final:>9.3f}{str(nstar):>12}")

    for j in range(len(files), nrows * ncols):
        axes[j // ncols][j % ncols].axis("off")

    fig.suptitle(
        f"Cumulative win-rate convergence by pair (settling band +/-{band:.0%})",
        fontsize=13,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(out, dpi=130)
    print(f"\nplot written: {out}")
