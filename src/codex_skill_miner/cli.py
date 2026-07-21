"""Command-line entry point for the Codex Skill Miner foundation."""

from pathlib import Path

import typer

from .adapters import NormalizedJsonAdapter, NormalizedSessionLoadError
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


@app.command("validate-session")
def validate_session(
    session_file: Path,
    json_output: bool = typer.Option(False, "--json", help="Print the full canonical JSON record."),
) -> None:
    """Load one normalized JSON session and report validation success."""

    try:
        record = NormalizedJsonAdapter().load_path(session_file)
    except NormalizedSessionLoadError as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error
    except Exception as error:
        typer.echo("Error: unexpected failure while validating session.", err=True)
        raise typer.Exit(code=1) from error

    if json_output:
        typer.echo(record.model_dump_json(indent=2))
        return
    typer.echo(
        f"Validated session {record.session_id} "
        f"({len(record.events)} events; {record.git_linkage_state.value})."
    )
