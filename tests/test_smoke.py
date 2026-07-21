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


def test_cli_without_arguments_prints_the_product_welcome() -> None:
    result = CliRunner().invoke(app)

    assert result.exit_code == 0
    assert result.output == (
        "Codex Skill Miner\n\n"
        "Offline-first tools for mining reusable AI engineering workflows.\n\n"
        "Commands\n\n"
            "architecture       Show architecture boundaries\n"
            "validate-session   Validate one canonical workflow session\n"
            "mine               Mine a canonical dataset into evaluation.json\n"
            "write-workflows    Write deterministic artifacts for qualified workflows\n"
            "demo               Run the bundled judge demonstration\n\n"
            "Run:\n"
        "  skill-miner <command> --help\n"
    )
