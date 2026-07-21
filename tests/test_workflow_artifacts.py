import json
from pathlib import Path

from typer.testing import CliRunner

from codex_skill_miner.cli import app
from codex_skill_miner.workflow_artifacts import (
    qualified_workflows_from_evaluation,
    write_workflow_artifacts,
)


ROOT = Path(__file__).resolve().parents[1]


def _group(digest: str, *, qualified: bool = True) -> dict[str, object]:
    return {
        "fingerprint_id": f"sha256:{digest}",
        "canonical_representation": "inspect|search|edit|targeted-test|full-test|commit",
        "supporting_commits": [
            {"session_id": "session-001", "commit_sha": "a" * 40},
            {"session_id": "session-002", "commit_sha": "b" * 40},
            {"session_id": "session-003", "commit_sha": "c" * 40},
        ],
        "successful_recurrence": 3,
        "success": {"numerator": 3, "denominator": 3},
        "completeness": {"numerator": 3, "denominator": 3},
        "qualified": qualified,
        "rationale": ["qualified"] if qualified else ["insufficient-recurrence"],
    }


def _evaluation(*groups: dict[str, object]) -> dict[str, object]:
    return {"schema_version": "1.0", "groups": list(groups)}


def test_qualified_only_generation_includes_direct_evidence(tmp_path: Path) -> None:
    digest = "a" * 64
    workflows = qualified_workflows_from_evaluation(
        _evaluation(_group(digest), _group("b" * 64, qualified=False))
    )

    paths = write_workflow_artifacts(workflows, tmp_path)

    assert [path.name for path in paths] == ["workflow.json", "workflow.md"]
    payload = json.loads((tmp_path / digest / "workflow.json").read_text(encoding="utf-8"))
    assert payload["steps"] == ["inspect", "search", "edit", "targeted-test", "full-test", "commit"]
    assert payload["qualification"] == {
        "successful_recurrence": 3,
        "success": {"numerator": 3, "denominator": 3},
        "completeness": {"numerator": 3, "denominator": 3},
        "rationale": ["qualified"],
    }
    assert payload["supporting_sessions"] == ["session-001", "session-002", "session-003"]
    markdown = (tmp_path / digest / "workflow.md").read_text(encoding="utf-8")
    assert "# Qualified Workflow" in markdown
    assert "Promotion and SKILL.md generation are not yet performed." in markdown


def test_unqualified_groups_are_excluded_from_artifacts(tmp_path: Path) -> None:
    workflows = qualified_workflows_from_evaluation(_evaluation(_group("b" * 64, qualified=False)))

    assert workflows == ()
    assert write_workflow_artifacts(workflows, tmp_path) == ()
    assert list(tmp_path.iterdir()) == []


def test_artifact_filenames_and_content_are_byte_stable(tmp_path: Path) -> None:
    first = qualified_workflows_from_evaluation(_evaluation(_group("b" * 64), _group("a" * 64)))
    second = qualified_workflows_from_evaluation(_evaluation(_group("a" * 64), _group("b" * 64)))

    first_paths = write_workflow_artifacts(first, tmp_path / "first")
    second_paths = write_workflow_artifacts(second, tmp_path / "second")

    assert [path.relative_to(tmp_path / "first") for path in first_paths] == [
        Path("a" * 64) / "workflow.json",
        Path("a" * 64) / "workflow.md",
        Path("b" * 64) / "workflow.json",
        Path("b" * 64) / "workflow.md",
    ]
    assert [path.relative_to(tmp_path / "second") for path in second_paths] == [
        path.relative_to(tmp_path / "first") for path in first_paths
    ]
    for first_path in first_paths:
        relative_path = first_path.relative_to(tmp_path / "first")
        assert first_path.read_bytes() == (tmp_path / "second" / relative_path).read_bytes()


def test_write_workflows_cli_uses_mine_evaluation(tmp_path: Path) -> None:
    runner = CliRunner()
    mining = tmp_path / "mining"
    artifacts = tmp_path / "workflows"
    mined = runner.invoke(
        app,
        [
            "mine",
            "--sessions",
            str(ROOT / "fixtures" / "sessions"),
            "--repo",
            str(ROOT / "fixtures" / "demo-repo.bundle"),
            "--output",
            str(mining),
        ],
    )

    result = runner.invoke(
        app,
        ["write-workflows", "--evaluation", str(mining / "evaluation.json"), "--output", str(artifacts)],
    )

    assert mined.exit_code == 0
    assert result.exit_code == 0
    assert result.output == f"Wrote 1 qualified workflow artifacts: {artifacts}\n"
    workflow_directories = [path for path in artifacts.iterdir() if path.is_dir()]
    assert len(workflow_directories) == 1
    assert (workflow_directories[0] / "workflow.json").is_file()
    assert (workflow_directories[0] / "workflow.md").is_file()


def test_write_workflows_cli_reports_invalid_output_path(tmp_path: Path) -> None:
    runner = CliRunner()
    evaluation = tmp_path / "evaluation.json"
    evaluation.write_text(json.dumps(_evaluation(_group("a" * 64))), encoding="utf-8")
    output_file = tmp_path / "not-a-directory"
    output_file.write_text("not a directory", encoding="utf-8")

    result = runner.invoke(
        app,
        ["write-workflows", "--evaluation", str(evaluation), "--output", str(output_file)],
    )

    assert result.exit_code == 1
    assert result.output.startswith(f"Error: could not write workflow artifacts to {output_file}:")
    assert "Traceback" not in result.output


def test_write_workflows_cli_reports_permission_error(tmp_path: Path, monkeypatch) -> None:
    runner = CliRunner()
    evaluation = tmp_path / "evaluation.json"
    evaluation.write_text(json.dumps(_evaluation(_group("a" * 64))), encoding="utf-8")
    output = tmp_path / "workflows"
    original_mkdir = Path.mkdir

    def deny_artifact_directory(path: Path, *args, **kwargs) -> None:
        if path.parent == output:
            raise PermissionError("permission denied")
        original_mkdir(path, *args, **kwargs)

    monkeypatch.setattr("codex_skill_miner.workflow_artifacts.Path.mkdir", deny_artifact_directory)
    result = runner.invoke(
        app,
        ["write-workflows", "--evaluation", str(evaluation), "--output", str(output)],
    )

    assert result.exit_code == 1
    assert result.output == f"Error: could not write workflow artifacts to {output}: permission denied\n"
    assert "Traceback" not in result.output
