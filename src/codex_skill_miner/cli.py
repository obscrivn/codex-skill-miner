"""Command-line entry point for the Codex Skill Miner foundation."""

from contextlib import contextmanager
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from typing import Iterator

import typer

from .adapters import NormalizedJsonAdapter, NormalizedSessionLoadError
from .architecture import ARCHITECTURE_CONTRACT
from .evaluation import evaluate_sessions, write_evaluation
from .workflow_artifacts import WorkflowArtifactError, load_qualified_workflows, write_workflow_artifacts


_DEMO_SESSIONS = Path("fixtures/sessions")
_DEMO_BUNDLE = Path("fixtures/demo-repo.bundle")


app = typer.Typer(
    add_completion=False,
    help="Offline-first tools for mining reusable AI engineering workflows.",
    invoke_without_command=True,
    no_args_is_help=False,
)


@app.callback()
def main(context: typer.Context) -> None:
    """Present a concise welcome screen when no command is selected."""

    if context.invoked_subcommand is None:
        typer.echo(
            "Codex Skill Miner\n\n"
            "Offline-first tools for mining reusable AI engineering workflows.\n\n"
            "Commands\n\n"
            "architecture       Show architecture boundaries\n"
            "validate-session   Validate one canonical workflow session\n"
            "mine               Mine a canonical dataset into evaluation.json\n"
            "write-workflows    Write deterministic artifacts for qualified workflows\n"
            "demo               Run the bundled judge demonstration\n\n"
            "Run:\n"
            "  skill-miner <command> --help"
        )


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


@app.command()
def mine(
    sessions: Path = typer.Option(..., "--sessions"),
    repo: Path = typer.Option(
        ...,
        "--repo",
        help="Git directory (for example: artifacts/demo-repo) or .bundle file (for example: fixtures/demo-repo.bundle).",
    ),
    output: Path = typer.Option(..., "--output"),
) -> None:
    """Evaluate a strict canonical dataset into deterministic evaluation JSON."""

    try:
        records = NormalizedJsonAdapter().load_directory(sessions)
        with _evidence_repository(repo) as repository:
            path = write_evaluation(evaluate_sessions(records, repository), output)
    except (NormalizedSessionLoadError, RuntimeError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Wrote evaluation: {path}")


@app.command("write-workflows")
def write_workflows(
    evaluation: Path = typer.Option(..., "--evaluation", help="Authoritative evaluation.json from mine."),
    output: Path = typer.Option(..., "--output", help="Directory for qualified workflow artifacts."),
) -> None:
    """Write JSON and Markdown artifacts for already-qualified workflow groups."""

    try:
        workflows = load_qualified_workflows(evaluation)
        write_workflow_artifacts(workflows, output)
    except WorkflowArtifactError as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Wrote {len(workflows)} qualified workflow artifacts: {output}")


@app.command()
def demo(
    output: Path = typer.Option(Path("artifacts/demo"), "--output", help="Directory for deterministic demo outputs."),
) -> None:
    """Run bundled mining and qualified-workflow artifact generation."""

    try:
        if not _DEMO_SESSIONS.is_dir():
            raise RuntimeError(f"demo sessions fixture directory not found: {_DEMO_SESSIONS}")
        if not _DEMO_BUNDLE.is_file():
            raise RuntimeError(f"demo Git bundle not found: {_DEMO_BUNDLE}")
        records = NormalizedJsonAdapter().load_directory(_DEMO_SESSIONS)
        with _evidence_repository(_DEMO_BUNDLE) as repository:
            evaluation = evaluate_sessions(records, repository)
        write_evaluation(evaluation, output)
        workflows = load_qualified_workflows(output / "evaluation.json")
        write_workflow_artifacts(workflows, output / "workflows")
    except (NormalizedSessionLoadError, WorkflowArtifactError, OSError, RuntimeError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo(f"Sessions loaded: {len(records)}")
    typer.echo(f"Exact groups found: {len(evaluation['groups'])}")
    typer.echo(f"Qualified workflows found: {len(workflows)}")
    typer.echo(f"Output: {output}")


@contextmanager
def _evidence_repository(repo: Path) -> Iterator[Path]:
    """Yield a repository directory, restoring a portable bundle when needed."""

    if repo.suffix != ".bundle":
        yield repo
        return

    with TemporaryDirectory(prefix="codex-skill-miner-") as temporary_directory:
        repository = Path(temporary_directory) / "repository"
        try:
            completed = subprocess.run(
                ["git", "clone", "--quiet", str(repo), str(repository)],
                check=False,
                capture_output=True,
                text=True,
            )
        except OSError as error:
            raise RuntimeError("could not execute Git to restore repository bundle") from error
        if completed.returncode != 0:
            detail = completed.stderr.strip() or "Git could not restore repository bundle"
            raise RuntimeError(f"could not restore repository bundle {repo}: {detail}")
        yield repository
