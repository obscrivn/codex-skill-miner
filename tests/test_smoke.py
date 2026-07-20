"""Smoke coverage for the Milestone 1 package and CLI."""

from typer.testing import CliRunner

from codex_skill_miner import __version__
from codex_skill_miner.cli import app


def test_package_has_initial_version() -> None:
    assert __version__ == "0.1.0"


def test_cli_help_describes_offline_first_purpose() -> None:
    result = CliRunner().invoke(app, ["--help"])

    assert result.exit_code == 0
    assert "Offline-first" in result.output
    assert "architecture" in result.output
