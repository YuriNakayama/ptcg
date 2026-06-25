"""Typer CLI: `python -m simulate <command>`.

  match       run N cabt matches between two cases and print the win-rate
  roundrobin  run N matches for every unordered pair of the given cases
  record      record (obs, action) pairs from a case agent for golden tests
  plot-conv   plot one pair's cumulative win-rate convergence from match JSONL
  plot-pairs  plot a grid of per-pair win-rate convergence from a JSONL dir

match / roundrobin / record drive the native cabt engine (Linux x86-64 only) —
run inside the linux/amd64 container (see backend/docker/README.md); on macOS the
engine import fails by design. plot-conv / plot-pairs only read JSONL and run
anywhere.
"""

from __future__ import annotations

import itertools
import logging
from collections import defaultdict
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from simulate.runner import MatchResult, run_series

app = typer.Typer(add_completion=False, help="Local cabt match runner.")
console = Console()


def _tally(results: list[MatchResult]) -> dict[str, dict[str, int]]:
    """name -> {wins, losses, draws}."""
    stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"wins": 0, "losses": 0, "draws": 0}
    )
    for r in results:
        for name in (r.player0, r.player1):
            _ = stats[name]
        if r.winner is None:
            stats[r.player0]["draws"] += 1
            stats[r.player1]["draws"] += 1
        else:
            loser = r.player1 if r.winner == r.player0 else r.player0
            stats[r.winner]["wins"] += 1
            stats[loser]["losses"] += 1
    return stats


def _print_table(title: str, stats: dict[str, dict[str, int]]) -> None:
    table = Table(title=title)
    table.add_column("agent")
    table.add_column("wins", justify="right")
    table.add_column("losses", justify="right")
    table.add_column("draws", justify="right")
    table.add_column("win%", justify="right")
    for name, s in sorted(stats.items(), key=lambda kv: -kv[1]["wins"]):
        played = s["wins"] + s["losses"] + s["draws"]
        rate = 100.0 * s["wins"] / played if played else 0.0
        table.add_row(
            name, str(s["wins"]), str(s["losses"]), str(s["draws"]), f"{rate:.1f}"
        )
    console.print(table)


@app.command()
def match(
    case_a: str = typer.Argument(..., help="e.g. rulebase/case1 or case1"),
    case_b: str = typer.Argument(..., help="e.g. rulebase/case2 or case2"),
    n: int = typer.Option(10, "--n", "-n", help="number of matches"),
    no_swap: bool = typer.Option(
        False, "--no-swap", help="keep fixed seats (do not alternate first player)"
    ),
    jsonl: str = typer.Option(
        "", "--jsonl", help="write one JSON record per match to this path"
    ),
) -> None:
    """Run N matches of CASE_A vs CASE_B and print the win-rate."""
    results = run_series(case_a, case_b, n=n, swap_seats=not no_swap)
    if jsonl:
        _write_jsonl(jsonl, results)
    _print_table(f"{case_a} vs {case_b} (n={n})", _tally(results))


@app.command()
def roundrobin(
    cases: list[str] = typer.Argument(..., help="case refs, e.g. case1 case2 case3"),
    n: int = typer.Option(10, "--n", "-n", help="matches per pair"),
    jsonl_dir: str = typer.Option(
        "", "--jsonl-dir", help="write <a>_vs_<b>.jsonl per pair into this dir"
    ),
) -> None:
    """Run N matches for every unordered pair of CASES and print a leaderboard."""
    all_results: list[MatchResult] = []
    for a, b in itertools.combinations(cases, 2):
        console.print(f"[bold]{a} vs {b}[/bold] (n={n})")
        pair = run_series(a, b, n=n, swap_seats=True)
        if jsonl_dir:
            Path(jsonl_dir).mkdir(parents=True, exist_ok=True)
            _write_jsonl(f"{jsonl_dir}/{Path(a).name}_vs_{Path(b).name}.jsonl", pair)
        _print_table(f"{a} vs {b}", _tally(pair))
        all_results.extend(pair)
    _print_table(
        f"Round-robin leaderboard ({len(cases)} cases, n={n}/pair)", _tally(all_results)
    )


@app.command()
def record(
    case: str = typer.Argument(..., help="case to record, e.g. case1"),
    opponents: list[str] = typer.Option(
        ["case1", "case2", "case3"],
        "--opponents",
        help="opponents to play (one match each)",
    ),
    max_records: int = typer.Option(400, "--max-records"),
    out: Path = typer.Option(
        Path("tests/unit/pipeline/rulebase/case1/snapshots"),
        "--out",
        help="output directory for <case>_golden.jsonl",
    ),
) -> None:
    """Record (obs, action) pairs from CASE for a golden characterization test."""
    from simulate.recording import record as record_case

    record_case(case, opponents, max_records=max_records, out_dir=out)


@app.command("plot-conv")
def plot_conv(
    jsonl: Path = typer.Argument(..., help="match JSONL from `match --jsonl`"),
    out: Path = typer.Option(..., "--out", help="output PNG path"),
    se_thresh: float = typer.Option(0.05, "--se-thresh"),
    band: float = typer.Option(0.03, "--band"),
) -> None:
    """Plot one pair's cumulative win-rate convergence."""
    from simulate.plots import plot_convergence

    plot_convergence(jsonl, out, se_thresh=se_thresh, band=band)


@app.command("plot-pairs")
def plot_pairs_cmd(
    pairs_dir: Path = typer.Argument(..., help="dir of <a>_vs_<b>.jsonl files"),
    out: Path = typer.Option(..., "--out", help="output PNG path"),
    band: float = typer.Option(0.03, "--band"),
) -> None:
    """Plot a grid of per-pair win-rate convergence."""
    from simulate.plots import plot_pairs

    plot_pairs(pairs_dir, out, band=band)


def _write_jsonl(path: str, results: list[MatchResult]) -> None:
    import json

    with open(path, "w", encoding="utf-8") as f:
        for i, r in enumerate(results):
            f.write(
                json.dumps(
                    {
                        "match": i,
                        "player0": r.player0,
                        "player1": r.player1,
                        "reward0": r.reward0,
                        "reward1": r.reward1,
                        "winner": r.winner,
                    }
                )
                + "\n"
            )


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    app()


if __name__ == "__main__":
    main()
