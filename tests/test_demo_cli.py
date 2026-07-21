import json
from pathlib import Path

from typer.testing import CliRunner

from codex_skill_miner.cli import app


ROOT = Path(__file__).resolve().parents[1]


def _workflow_files(output: Path) -> tuple[Path, Path, Path]:
    workflow_directories = [path for path in output.joinpath("workflows").iterdir() if path.is_dir()]
    assert len(workflow_directories) == 1
    workflow_directory = workflow_directories[0]
    return (
        workflow_directory / "workflow.json",
        workflow_directory / "workflow.md",
        workflow_directory / "workflow.html",
    )


def test_demo_writes_one_qualified_workflow(tmp_path: Path) -> None:
    output = tmp_path / "demo"

    result = CliRunner().invoke(app, ["demo", "--output", str(output)])

    assert result.exit_code == 0
    assert "🚀 Codex Skill Miner Demo" in result.output
    assert "📂 Sessions ................. 6" in result.output
    assert "🔗 Git Commits .............. 5" in result.output
    assert "🧬 Workflow Fingerprints .... 4" in result.output
    assert "🏆 Qualified Workflows ...... 1" in result.output
    assert "Qualified Workflow" in result.output
    assert "🔍 Inspect\n   ↓\n🔎 Search\n   ↓\n✏️ Edit" in result.output
    assert "📊 Qualification" in result.output
    assert "✓ Success ............. 3 / 3" in result.output
    assert "✓ Completeness ........ 3 / 3" in result.output
    assert "✓ Distinct Commits .... 3" in result.output
    assert "Generated Artifacts" in result.output
    assert "Workflow HTML:" in result.output
    assert "uv run skill-miner demo --open" in result.output
    assert "Or open manually:" in result.output
    evaluation = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    assert len([group for group in evaluation["groups"] if group["qualified"]]) == 1
    workflow_json, workflow_markdown, workflow_html = _workflow_files(output)
    assert workflow_json.is_file()
    assert workflow_markdown.is_file()
    assert workflow_html.is_file()
    assert workflow_html.read_bytes() == (ROOT / "docs" / "demo" / "index.html").read_bytes()


def test_demo_repeated_runs_are_byte_identical(tmp_path: Path) -> None:
    runner = CliRunner()
    first = tmp_path / "first"
    second = tmp_path / "second"

    assert runner.invoke(app, ["demo", "--output", str(first)]).exit_code == 0
    assert runner.invoke(app, ["demo", "--output", str(second)]).exit_code == 0

    first_json, first_markdown, first_html = _workflow_files(first)
    second_json, second_markdown, second_html = _workflow_files(second)
    assert (first / "evaluation.json").read_bytes() == (second / "evaluation.json").read_bytes()
    assert first_json.read_bytes() == second_json.read_bytes()
    assert first_markdown.read_bytes() == second_markdown.read_bytes()
    assert first_html.read_bytes() == second_html.read_bytes()


def test_demo_open_uses_standard_browser_opener(monkeypatch, tmp_path: Path) -> None:
    opened: list[str] = []
    monkeypatch.setattr("codex_skill_miner.cli.webbrowser.open", lambda url: opened.append(url) or True)

    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "demo"), "--open"])

    assert result.exit_code == 0
    assert len(opened) == 1
    assert opened[0].startswith("file://")
    assert opened[0].endswith("/workflow.html")
    assert "Opened workflow.html in the default browser." in result.output


def test_demo_open_browser_failure_is_nonfatal(monkeypatch, tmp_path: Path) -> None:
    def unavailable(_: str) -> bool:
        raise RuntimeError("browser unavailable")

    monkeypatch.setattr("codex_skill_miner.cli.webbrowser.open", unavailable)
    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "demo"), "--open"])

    assert result.exit_code == 0
    assert "Browser opening was unavailable; use the manual path above." in result.output


def test_demo_does_not_open_browser_without_open_option(monkeypatch, tmp_path: Path) -> None:
    def unexpected(_: str) -> bool:
        raise AssertionError("browser opener should not run")

    monkeypatch.setattr("codex_skill_miner.cli.webbrowser.open", unexpected)
    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "demo")])

    assert result.exit_code == 0


def test_demo_reports_missing_fixture_directory(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr("codex_skill_miner.cli._DEMO_SESSIONS", tmp_path / "missing-sessions")

    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "output")])

    assert result.exit_code == 1
    assert f"Error: demo sessions fixture directory not found: {tmp_path / 'missing-sessions'}" in result.output
    assert "Traceback" not in result.output


def test_demo_reports_invalid_bundle(monkeypatch, tmp_path: Path) -> None:
    invalid_bundle = tmp_path / "invalid.bundle"
    invalid_bundle.write_text("not a Git bundle\n", encoding="utf-8")
    monkeypatch.setattr("codex_skill_miner.cli._DEMO_BUNDLE", invalid_bundle)

    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "output")])

    assert result.exit_code == 1
    assert f"Error: could not restore repository bundle {invalid_bundle}:" in result.output
    assert "Traceback" not in result.output


def test_demo_reports_output_write_failure(tmp_path: Path) -> None:
    output_file = tmp_path / "not-a-directory"
    output_file.write_text("not a directory", encoding="utf-8")

    result = CliRunner().invoke(app, ["demo", "--output", str(output_file)])

    assert result.exit_code == 1
    assert f"Error: [Errno 17] File exists: '{output_file}'" in result.output
    assert "Traceback" not in result.output
