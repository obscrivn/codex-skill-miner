"""Command-line entry point for the Codex Skill Miner foundation."""

import typer

from .architecture import ARCHITECTURE_CONTRACT


app = typer.Typer(
    add_completion=False,
    help="Offline-first tools for mining reusable AI engineering workflows.",
    no_args_is_help=True,
)


@app.callback()
def main() -> None:
    """Expose the Milestone 1 command surface without performing analysis."""


@app.command()
def architecture() -> None:
    """Print the architecture boundaries established in Milestone 1."""

    typer.echo(f"offline_first={ARCHITECTURE_CONTRACT.offline_first}")
    typer.echo(f"normalized_sessions_only={ARCHITECTURE_CONTRACT.normalized_sessions_only}")
    typer.echo(f"enrichment_implemented={ARCHITECTURE_CONTRACT.enrichment_implemented}")
