"""Command-line entry point for the Codex Skill Miner foundation."""

from contextlib import contextmanager
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from typing import Iterator
import webbrowser

import typer

from . import __version__
from .adapters import NormalizedJsonAdapter, NormalizedSessionLoadError
from .architecture import ARCHITECTURE_CONTRACT
from .evaluation import evaluate_sessions, write_evaluation
from .workflow_artifacts import (
    WorkflowArtifactError,
    activity_dashboard,
    load_workflow_presentation,
    qualification_statement,
    write_workflow_artifacts,
)


_DEMO_SESSIONS = Path("fixtures/sessions")
_DEMO_BUNDLE = Path("fixtures/demo-repo.bundle")


def _landing_page() -> str:
    """Return the fixed, fast root-command landing page."""

    return (
        "+----------------------------------------------------------+\n"
        "|                    CODEX SKILL MINER                     |\n"
        "|       Deterministic AI engineering workflow mining       |\n"
        "+----------------------------------------------------------+\n\n"
        f"Version: {__version__}\n"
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
        "  and developer documentation."
    )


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
        typer.echo(_landing_page())


@app.command()
def version() -> None:
    """Print the current application version."""

    typer.echo(f"skill-miner {__version__}")


@app.command()
def help() -> None:
    """Print the root command overview."""

    typer.echo(_landing_page())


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
        workflows, presentation = load_workflow_presentation(evaluation)
        write_workflow_artifacts(workflows, output, presentation)
    except WorkflowArtifactError as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error
    typer.echo(f"Wrote {len(workflows)} qualified workflow artifacts: {output}")


@app.command()
def demo(
    output: Path = typer.Option(Path("artifacts/demo"), "--output", help="Directory for deterministic demo outputs."),
    open_report: bool = typer.Option(
        False,
        "--open",
        help="Open the generated qualified workflow HTML report when available.",
    ),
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
        resolved_commits = sum(
            session["commit_resolved"]
            for group in evaluation["groups"]
            for session in group["sessions"]
        )
        write_evaluation(evaluation, output)
        workflows, presentation = load_workflow_presentation(output / "evaluation.json")
        write_workflow_artifacts(workflows, output / "workflows", presentation)
    except (NormalizedSessionLoadError, WorkflowArtifactError, OSError, RuntimeError, ValueError) as error:
        typer.echo(f"Error: {error}", err=True)
        raise typer.Exit(code=1) from error

    typer.echo("🚀 Codex Skill Miner Demo\n")
    typer.echo(f"📂 Sessions ................. {len(records)}")
    typer.echo(f"🔗 Git Commits .............. {resolved_commits}")
    typer.echo(f"🧬 Workflow Fingerprints .... {len(evaluation['groups'])}")
    typer.echo(f"🏆 Qualified Workflows ...... {len(workflows)}")
    typer.echo("\n──────────────────────────────────────────────")

    evaluation_path = output / "evaluation.json"
    if not workflows:
        typer.echo("\nGenerated artifact\n")
        typer.echo(f"  Evaluation: {evaluation_path}")
        typer.echo("\nNext step: Open evaluation.json to inspect unqualified group rationale.")
        return

    workflow = workflows[0]
    workflow_directory = output / "workflows" / workflow.workflow_id
    workflow_json = workflow_directory / "workflow.json"
    workflow_markdown = workflow_directory / "workflow.md"
    workflow_html = workflow_directory / "workflow.html"
    typer.echo("\nQualified Workflow\n")
    typer.echo("\n   ↓\n".join(activity_dashboard(step) for step in workflow.steps))
    typer.echo("\n──────────────────────────────────────────────\n")
    typer.echo("📊 Qualification\n")
    typer.echo(f"✓ Success ............. {workflow.success_numerator} / {workflow.success_denominator}")
    typer.echo(
        f"✓ Completeness ........ {workflow.completeness_numerator} / "
        f"{workflow.completeness_denominator}"
    )
    typer.echo(f"✓ Distinct Commits .... {len(workflow.supporting_commits)}")
    typer.echo("\nGenerated Artifacts\n")
    typer.echo(f"  Evaluation:   {evaluation_path}")
    typer.echo(f"  Workflow JSON: {workflow_json}")
    typer.echo(f"  Workflow Markdown: {workflow_markdown}")
    typer.echo(f"  Workflow HTML: {workflow_html}")
    typer.echo(f"\n{qualification_statement(workflow)}")
    typer.echo("\nOpen the HTML report:\n")
    typer.echo("  uv run skill-miner demo --open")
    typer.echo(f"  Or open manually: {workflow_html}")

    if open_report:
        try:
            opened = webbrowser.open(workflow_html.resolve().as_uri())
        except Exception:
            opened = False
        if opened:
            typer.echo("\nOpened workflow.html in the default browser.")
        else:
            typer.echo("\nBrowser opening was unavailable; use the manual path above.")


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
