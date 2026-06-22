"""CLI tests using typer's CliRunner."""

from __future__ import annotations

from pathlib import Path

from typer.testing import CliRunner

from dataset.cli import app


def test_list_cmd_empty_data_root_prints_no_matches(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["list", "--data-root", str(tmp_path)])
    assert result.exit_code == 0
    assert "no matches" in result.stdout
