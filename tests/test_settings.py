from __future__ import annotations

from pathlib import Path

from eduinsight_ai.config.settings import Settings, ensure_artifact_root, get_settings


def test_settings_reads_env_overrides(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("APP_NAME", "EduInsight-AI Test")
    monkeypatch.setenv("API_PORT", "9100")
    monkeypatch.setenv("CELERY_TASK_ALWAYS_EAGER", "false")
    monkeypatch.setenv("ARTIFACT_ROOT", str(tmp_path / "artifacts"))

    settings = Settings()

    assert settings.app_name == "EduInsight-AI Test"
    assert settings.api_port == 9100
    assert settings.celery_task_always_eager is False
    assert settings.artifact_root == tmp_path / "artifacts"


def test_get_settings_reads_latest_env_without_creating_directories(monkeypatch, tmp_path: Path) -> None:
    artifact_root = tmp_path / "generated_artifacts"
    monkeypatch.setenv("ARTIFACT_ROOT", str(artifact_root))
    first = get_settings()
    monkeypatch.setenv("APP_NAME", "EduInsight-AI Reloaded")
    second = get_settings()

    assert first.artifact_root == artifact_root
    assert artifact_root.exists() is False
    assert second.app_name == "EduInsight-AI Reloaded"


def test_ensure_artifact_root_creates_directory(monkeypatch, tmp_path: Path) -> None:
    artifact_root = tmp_path / "created_artifacts"
    monkeypatch.setenv("ARTIFACT_ROOT", str(artifact_root))

    created = ensure_artifact_root()

    assert created == artifact_root
    assert artifact_root.exists()
    assert artifact_root.is_dir()
