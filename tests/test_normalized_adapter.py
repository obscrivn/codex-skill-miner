"""Behavioral coverage for normalized JSON session ingestion."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from codex_skill_miner.adapters import NormalizedJsonAdapter, NormalizedSessionLoadError
from codex_skill_miner.cli import app


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
FIXTURE = REPOSITORY_ROOT / "fixtures" / "sessions" / "canonical-session.json"


def test_adapter_loads_the_canonical_fixture() -> None:
    record = NormalizedJsonAdapter().load_path(FIXTURE)

    assert record.session_id == "canonical-session-001"
    assert record.commit_sha == "abcdef0123456789abcdef0123456789abcdef01"
    assert tuple(event.sequence for event in record.events) == (0, 1, 2, 3)
    assert record.events[2].validation is not None
    assert record.events[2].validation.exit_code == 0


def test_adapter_rejects_non_object_json() -> None:
    with pytest.raises(NormalizedSessionLoadError, match="JSON object"):
        NormalizedJsonAdapter().load_text("[]")


def test_adapter_reports_invalid_json_with_location() -> None:
    with pytest.raises(NormalizedSessionLoadError, match="line 1, column 2"):
        NormalizedJsonAdapter().load_text("{")


def test_adapter_reports_contract_validation_errors() -> None:
    invalid_session = FIXTURE.read_text(encoding="utf-8").replace('"sequence": 3', '"sequence": 2')

    with pytest.raises(NormalizedSessionLoadError, match="strictly increasing"):
        NormalizedJsonAdapter().load_text(invalid_session, source_name="invalid-fixture")


def test_adapter_rejects_unknown_contract_fields() -> None:
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    payload["unexpected"] = "value"

    with pytest.raises(NormalizedSessionLoadError, match="Extra inputs"):
        NormalizedJsonAdapter().load_text(json.dumps(payload))


def test_adapter_rejects_invalid_utf8(tmp_path: Path) -> None:
    invalid_utf8 = tmp_path / "invalid-utf8.json"
    invalid_utf8.write_bytes(b"\x80")

    with pytest.raises(NormalizedSessionLoadError, match="valid UTF-8"):
        NormalizedJsonAdapter().load_path(invalid_utf8)


def test_validate_session_cli_prints_a_concise_summary_by_default() -> None:
    result = CliRunner().invoke(app, ["validate-session", str(FIXTURE)])

    assert result.exit_code == 0
    assert result.output == "Validated session canonical-session-001 (4 events; explicit-commit).\n"


def test_validate_session_cli_prints_canonical_json_with_json_option() -> None:
    result = CliRunner().invoke(app, ["validate-session", str(FIXTURE), "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["session_id"] == "canonical-session-001"
    assert payload["commit_sha"] == "abcdef0123456789abcdef0123456789abcdef01"


def test_validate_session_cli_json_output_is_deterministic() -> None:
    runner = CliRunner()
    first = runner.invoke(app, ["validate-session", str(FIXTURE), "--json"])
    second = runner.invoke(app, ["validate-session", str(FIXTURE), "--json"])

    assert first.exit_code == second.exit_code == 0
    assert first.output == second.output


def test_validate_session_cli_returns_a_clear_error_for_missing_file() -> None:
    result = CliRunner().invoke(app, ["validate-session", "fixtures/sessions/missing.json"])

    assert result.exit_code == 1
    assert "could not read session file" in result.output


def test_validate_session_cli_returns_a_clear_error_for_schema_violation(tmp_path: Path) -> None:
    invalid_session = tmp_path / "invalid-session.json"
    invalid_session.write_text(
        FIXTURE.read_text(encoding="utf-8").replace('"sequence": 3', '"sequence": 2'),
        encoding="utf-8",
    )

    result = CliRunner().invoke(app, ["validate-session", str(invalid_session)])

    assert result.exit_code == 1
    assert "invalid normalized session" in result.output
    assert "Traceback" not in result.output


def test_validate_session_cli_hides_unexpected_adapter_exceptions(monkeypatch: pytest.MonkeyPatch) -> None:
    class FailingAdapter:
        def load_path(self, path: Path) -> None:
            raise RuntimeError("internal detail")

    monkeypatch.setattr("codex_skill_miner.cli.NormalizedJsonAdapter", FailingAdapter)

    result = CliRunner().invoke(app, ["validate-session", str(FIXTURE)])

    assert result.exit_code == 1
    assert "unexpected failure while validating session" in result.output
    assert "internal detail" not in result.output
    assert "Traceback" not in result.output
