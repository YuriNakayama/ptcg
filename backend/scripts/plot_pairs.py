"""Plot cumulative win-rate trajectories for every match-up in a grid.

Reads all `<a>_vs_<b>.jsonl` files in a directory (from
`python -m simulate roundrobin ... --jsonl-dir`) and draws each pair's
cumulative win-rate (of the first-named case) as a subplot, with the binomial
95% CI band and the final rate marked. Also prints the per-pair settling
convergence point (smallest N after which the cumulative rate stays within
+/- band of its final value).

Usage:
  .venv/bin/python scripts/plot_pairs.py data/output/simulate/pairs \
      --out data/output/simulate/pairs_grid.png
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


def load(path: Path) -> tuple[str, str, np.ndarray]:
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    name_a, name_b = rows[0]["player0"], rows[0]["player1"]
    out = []
    for r in rows:
        if r["winner"] is None:
            out.append(0.5)
        elif r["winner"] == name_a:
            out.append(1.0)
        else:
            out.append(0.0)
    return name_a, name_b, np.array(out, dtype=float)


def settling(rate: np.ndarray, band: float) -> int | None:
    final = rate[-1]
    inside = np.abs(rate - final) <= band
    for i in range(len(rate)):
        if inside[i:].all():
            return i + 1
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs_dir", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--band", type=float, default=0.03)
    args = ap.parse_args()

    files = sorted(args.pairs_dir.glob("*.jsonl"))
    if not files:
        raise SystemExit(f"no .jsonl files in {args.pairs_dir}")

    ncols = 2 if len(files) <= 4 else 3
    nrows = math.ceil(len(files) / ncols)
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(5.2 * ncols, 3.4 * nrows), squeeze=False
    )

    print(f"{'pair':<22}{'final A':>9}{'settle n*':>12}")
    for idx, path in enumerate(files):
        name_a, name_b, out = load(path)
        n = np.arange(1, len(out) + 1)
        rate = np.cumsum(out) / n
        ci = 1.96 * np.sqrt(np.clip(rate * (1 - rate), 1e-9, None) / n)
        final = rate[-1]
        nstar = settling(rate, args.band)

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
        f"Cumulative win-rate convergence by pair (settling band +/-{args.band:.0%})",
        fontsize=13,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    fig.savefig(args.out, dpi=130)
    print(f"\nplot written: {args.out}")


if __name__ == "__main__":
    main()
