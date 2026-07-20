"""Protect the Milestone 1 offline-first and evidence-before-AI boundaries."""

from pathlib import Path

from codex_skill_miner.architecture import ARCHITECTURE_CONTRACT


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def test_offline_core_contract_is_explicit() -> None:
    assert ARCHITECTURE_CONTRACT.offline_first is True
    assert ARCHITECTURE_CONTRACT.normalized_sessions_only is True
    assert ARCHITECTURE_CONTRACT.enrichment_implemented is False


def test_foundation_has_no_openai_runtime_dependency() -> None:
    project_metadata = (REPOSITORY_ROOT / "pyproject.toml").read_text().lower()

    assert "openai" not in project_metadata
    assert "httpx" not in project_metadata
    assert "requests" not in project_metadata
