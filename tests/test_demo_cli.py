import json
from pathlib import Path

from typer.testing import CliRunner

from codex_skill_miner.cli import app


def _workflow_files(output: Path) -> tuple[Path, Path]:
    workflow_directories = [path for path in output.joinpath("workflows").iterdir() if path.is_dir()]
    assert len(workflow_directories) == 1
    workflow_directory = workflow_directories[0]
    return workflow_directory / "workflow.json", workflow_directory / "workflow.md"


def test_demo_writes_one_qualified_workflow(tmp_path: Path) -> None:
    output = tmp_path / "demo"

    result = CliRunner().invoke(app, ["demo", "--output", str(output)])

    assert result.exit_code == 0
    assert result.output == (
        "Sessions loaded: 6\n"
        "Exact groups found: 4\n"
        "Qualified workflows found: 1\n"
        f"Output: {output}\n"
    )
    evaluation = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    assert len([group for group in evaluation["groups"] if group["qualified"]]) == 1
    workflow_json, workflow_markdown = _workflow_files(output)
    assert workflow_json.is_file()
    assert workflow_markdown.is_file()


def test_demo_repeated_runs_are_byte_identical(tmp_path: Path) -> None:
    runner = CliRunner()
    first = tmp_path / "first"
    second = tmp_path / "second"

    assert runner.invoke(app, ["demo", "--output", str(first)]).exit_code == 0
    assert runner.invoke(app, ["demo", "--output", str(second)]).exit_code == 0

    first_json, first_markdown = _workflow_files(first)
    second_json, second_markdown = _workflow_files(second)
    assert (first / "evaluation.json").read_bytes() == (second / "evaluation.json").read_bytes()
    assert first_json.read_bytes() == second_json.read_bytes()
    assert first_markdown.read_bytes() == second_markdown.read_bytes()


def test_demo_reports_missing_fixture_directory(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr("codex_skill_miner.cli._DEMO_SESSIONS", tmp_path / "missing-sessions")

    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "output")])

    assert result.exit_code == 1
    assert result.output == f"Error: demo sessions fixture directory not found: {tmp_path / 'missing-sessions'}\n"
    assert "Traceback" not in result.output


def test_demo_reports_invalid_bundle(monkeypatch, tmp_path: Path) -> None:
    invalid_bundle = tmp_path / "invalid.bundle"
    invalid_bundle.write_text("not a Git bundle\n", encoding="utf-8")
    monkeypatch.setattr("codex_skill_miner.cli._DEMO_BUNDLE", invalid_bundle)

    result = CliRunner().invoke(app, ["demo", "--output", str(tmp_path / "output")])

    assert result.exit_code == 1
    assert result.output.startswith(f"Error: could not restore repository bundle {invalid_bundle}:")
    assert "Traceback" not in result.output


def test_demo_reports_output_write_failure(tmp_path: Path) -> None:
    output_file = tmp_path / "not-a-directory"
    output_file.write_text("not a directory", encoding="utf-8")

    result = CliRunner().invoke(app, ["demo", "--output", str(output_file)])

    assert result.exit_code == 1
    assert result.output.startswith(f"Error: [Errno 17] File exists: '{output_file}'")
    assert "Traceback" not in result.output
