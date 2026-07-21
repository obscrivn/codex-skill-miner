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
        "+----------------------------------------------------------+\n"
        "|                    CODEX SKILL MINER                     |\n"
        "|       Deterministic AI engineering workflow mining       |\n"
        "+----------------------------------------------------------+\n\n"
        "Version: 0.1.0\n"
        "Repository: https://github.com/obscrivn/codex-skill-miner\n\n"
        "Pipeline\n\n"
        "  Canonical Sessions → Git Evidence → Fingerprints\n"
        "  → Qualification → Workflow Artifacts\n\n"
        "Available Commands\n\n"
        "  🏗  architecture        Show architectural boundaries\n"
        "  ✅ validate-session     Validate one canonical session\n"
        "  ⛏  mine                Discover qualified workflows\n"
        "  📄 write-workflows     Generate workflow artifacts\n"
        "  🎬 demo                Run the complete demonstration\n"
        "  📦 version             Show application version\n"
        "  ❓ help                Show command help\n\n"
        "Quick Start\n\n"
        "  git clone https://github.com/obscrivn/codex-skill-miner.git\n"
        "  cd codex-skill-miner\n"
        "  uv sync --frozen --dev\n"
        "  uv run skill-miner demo\n\n"
        "Examples\n\n"
        "  uv run skill-miner demo\n"
        "      Run the complete judge demonstration\n\n"
        "  uv run skill-miner mine --help\n"
        "      Show mining options\n\n"
        "  uv run skill-miner validate-session fixtures/sessions/demo-success-001.json\n"
        "      Validate one canonical session\n\n"
        "More Information\n\n"
        "  See README.md for installation, architecture,\n"
        "  and developer documentation.\n"
    )


def test_cli_version_prints_the_current_version() -> None:
    result = CliRunner().invoke(app, ["version"])

    assert result.exit_code == 0
    assert result.output == "skill-miner 0.1.0\n"


def test_cli_help_command_prints_the_root_landing_page() -> None:
    runner = CliRunner()

    root = runner.invoke(app)
    help_command = runner.invoke(app, ["help"])

    assert root.exit_code == help_command.exit_code == 0
    assert help_command.output == root.output
