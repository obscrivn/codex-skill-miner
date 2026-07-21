import json
from pathlib import Path
import subprocess

from typer.testing import CliRunner

from codex_skill_miner.cli import app


ROOT = Path(__file__).resolve().parents[1]


def test_mine_accepts_repository_directory(tmp_path: Path) -> None:
    repo = tmp_path / "demo-repo"
    subprocess.run(["git", "clone", "--quiet", str(ROOT / "fixtures" / "demo-repo.bundle"), str(repo)], check=True)
    output = tmp_path / "output"
    result = CliRunner().invoke(app, ["mine", "--sessions", str(ROOT / "fixtures" / "sessions"), "--repo", str(repo), "--output", str(output)])

    assert result.exit_code == 0
    payload = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    assert payload["schema_version"] == "1.0"
    assert len([group for group in payload["groups"] if group["qualified"]]) == 1

    second_output = tmp_path / "second-output"
    second = CliRunner().invoke(app, ["mine", "--sessions", str(ROOT / "fixtures" / "sessions"), "--repo", str(repo), "--output", str(second_output)])
    assert second.exit_code == 0
    assert (output / "evaluation.json").read_bytes() == (second_output / "evaluation.json").read_bytes()


def test_mine_accepts_bundle_without_mutating_it(tmp_path: Path) -> None:
    bundle = ROOT / "fixtures" / "demo-repo.bundle"
    before = bundle.read_bytes()
    output = tmp_path / "output"

    result = CliRunner().invoke(
        app,
        [
            "mine",
            "--sessions",
            str(ROOT / "fixtures" / "sessions"),
            "--repo",
            str(bundle),
            "--output",
            str(output),
        ],
    )

    assert result.exit_code == 0
    payload = json.loads((output / "evaluation.json").read_text(encoding="utf-8"))
    assert len([group for group in payload["groups"] if group["qualified"]]) == 1
    assert bundle.read_bytes() == before
