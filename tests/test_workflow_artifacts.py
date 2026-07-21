import json
from pathlib import Path

from typer.testing import CliRunner

from codex_skill_miner.cli import app
from codex_skill_miner.workflow_artifacts import (
    activity_dashboard,
    activity_detail,
    activity_phase,
    activity_visual,
    engineering_phases,
    qualified_workflows_from_evaluation,
    technical_qualification_statement,
    WorkflowPresentationContext,
    workflow_analysis,
    workflow_reusability_statement,
    workflow_summary,
    workflow_title,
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


def test_activity_presentation_uses_fixed_display_mapping() -> None:
    assert activity_detail("inspect") == "Inspect the repository and relevant context"
    assert activity_detail("search") == "Locate the relevant code, files, or references"
    assert activity_detail("edit") == "Implement the focused change"
    assert activity_detail("targeted-test") == "Run tests focused on the changed behavior"
    assert activity_detail("full-test") == "Run the complete validation suite"
    assert activity_detail("commit") == "Commit the validated change"
    assert activity_visual("inspect") == "Inspect repository"
    assert activity_dashboard("inspect") == "🔍 Inspect"
    assert activity_dashboard("targeted-test") == "🧪 Targeted Test"
    assert activity_dashboard("unknown") == "Unknown activity: unknown"
    assert activity_detail("unknown") == "Unknown activity: unknown"
    assert activity_phase("inspect") == activity_phase("search") == "Discovery"
    assert activity_phase("edit") == "Implementation"
    assert activity_phase("targeted-test") == activity_phase("full-test") == "Staged Validation"
    assert activity_phase("commit") == "Finalization"


def test_standard_workflow_presentation_is_deterministic() -> None:
    steps = ("inspect", "search", "edit", "targeted-test", "full-test", "commit")

    assert workflow_title(steps) == "Inspect, Edit, Test, and Commit Workflow"
    assert workflow_summary(steps) == (
        "This workflow inspects the repository, searches for the relevant code, "
        "implements a focused change, validates it with targeted and full tests, "
        "and commits the verified result."
    )
    assert workflow_analysis(steps) == (
        "This is a validation-first engineering workflow: repository understanding "
        "precedes modification, targeted testing precedes full regression testing, "
        "and commit occurs only after successful validation."
    )
    assert engineering_phases(steps) == (
        ("Discovery", ("inspect", "search")),
        ("Implementation", ("edit",)),
        ("Staged Validation", ("targeted-test", "full-test")),
        ("Finalization", ("commit",)),
    )


def test_qualified_only_generation_includes_direct_evidence(tmp_path: Path) -> None:
    digest = "a" * 64
    workflows = qualified_workflows_from_evaluation(
        _evaluation(_group(digest), _group("b" * 64, qualified=False))
    )

    paths = write_workflow_artifacts(
        workflows,
        tmp_path,
        WorkflowPresentationContext(
            session_count=6,
            fingerprint_group_count=4,
            qualified_workflow_count=1,
        ),
    )

    assert [path.name for path in paths] == ["workflow.json", "workflow.md", "workflow.html"]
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
    assert markdown.startswith("# Qualified Workflow Artifact\n")
    assert "## Engineering Phases" in markdown
    assert "**Staged Validation:**" in markdown
    assert "## Ordered Activities" in markdown
    assert "The workflow contains the following ordered activities:" in markdown
    assert "1. `inspect`" in markdown
    assert "## Qualification" in markdown
    assert technical_qualification_statement(workflows[0]) in markdown
    assert "- Success: `3/3`" in markdown
    assert "## Evidence" in markdown
    assert "## Technical Details" in markdown
    assert "## Promotion Status" in markdown
    assert "SKILL.md promotion has not occurred." in markdown
    assert "validation-first engineering workflow" not in markdown
    assert "What problem is Codex Skill Miner solving?" not in markdown
    html = (tmp_path / digest / "workflow.html").read_text(encoding="utf-8")
    assert "<title>Inspect, Edit, Test, and Commit Workflow | Codex Skill Miner</title>" in html
    assert "Automatically discovered one qualified reusable engineering workflow candidate from 6 canonical AI-assisted development sessions." in html
    assert "analyzing 6 canonical engineering sessions" in html
    assert "identified 4 exact workflow fingerprints and qualified 1 workflow" in html
    assert "<h2>How the workflow was discovered</h2>" in html
    assert "<h3>Step 1: Analyze</h3>" in html
    assert "<h3>Step 2: Discover</h3>" in html
    assert "<h3>Step 3: Qualify</h3>" in html
    assert "<h2>Discovery Summary</h2>" in html
    assert "<strong>Sessions analyzed</strong><span>6</span>" in html
    assert "<strong>Exact workflow groups</strong><span>4</span>" in html
    assert "<strong>Qualified workflows</strong><span>1</span>" in html
    assert "<strong>Supporting commits</strong><span>3</span>" in html
    assert "<h2>Why this matters</h2>" in html
    assert "<h2>Qualified Engineering Workflow</h2>" in html
    assert "🔍 Inspect Repository" in html
    assert "✅ Run Full Validation" in html
    assert "<h2>Engineering Pattern</h2>" in html
    assert "This workflow follows a validation-first engineering approach." in html
    assert "<h2>Why deterministic qualification matters</h2>" in html
    assert "<span>Discovery</span>" in html
    assert "<span>Validation</span>" in html
    assert "<h2>Technical appendix</h2>" in html
    assert "<h2>Future Evolution</h2>" in html
    assert html.index("<h2>Future Evolution</h2>") < html.index("<h2>Technical appendix</h2>")
    assert "Optional AI enrichment was not applied. This report was generated entirely from deterministic workflow and Git evidence." in html
    assert "<script" not in html
    assert "http://" not in html
    assert "https://" not in html
    assert workflow_reusability_statement(workflows[0]).startswith("This workflow is reusable")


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
        Path("a" * 64) / "workflow.html",
        Path("b" * 64) / "workflow.json",
        Path("b" * 64) / "workflow.md",
        Path("b" * 64) / "workflow.html",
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
    assert (workflow_directories[0] / "workflow.html").is_file()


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
