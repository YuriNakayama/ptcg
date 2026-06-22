"""Typer CLI: `python -m simulate <command>`.

  match       run N cabt matches between two cases and print the win-rate
  roundrobin  run N matches for every unordered pair of the given cases

The native cabt engine is Linux x86-64 only — run inside the linux/amd64
container (see infra/docker/README.md). On macOS the import fails by design.
"""

from __future__ import annotations

import itertools
import logging
from collections import defaultdict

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
            from pathlib import Path

            Path(jsonl_dir).mkdir(parents=True, exist_ok=True)
            _write_jsonl(f"{jsonl_dir}/{Path(a).name}_vs_{Path(b).name}.jsonl", pair)
        _print_table(f"{a} vs {b}", _tally(pair))
        all_results.extend(pair)
    _print_table(
        f"Round-robin leaderboard ({len(cases)} cases, n={n}/pair)", _tally(all_results)
    )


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
