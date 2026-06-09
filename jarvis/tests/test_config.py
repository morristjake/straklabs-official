from __future__ import annotations

import pytest

from jarvis.config import JarvisConfig, load_config, load_secrets


def test_defaults_validate():
    cfg = JarvisConfig()
    assert cfg.routing.default_tier == "local_fast"
    assert cfg.models.tiers["cloud_smart"].backend == "openrouter"
    assert cfg.voice.stt.device == "cpu"


def test_load_missing_file_uses_defaults(tmp_path):
    cfg = load_config(tmp_path / "nope.yaml")
    assert cfg.voice.enabled is True


def test_load_partial_yaml_overrides(tmp_path):
    p = tmp_path / "config.yaml"
    p.write_text(
        "voice:\n  enabled: false\nrouting:\n  default_tier: cloud_smart\n",
        encoding="utf-8",
    )
    cfg = load_config(p)
    assert cfg.voice.enabled is False
    assert cfg.routing.default_tier == "cloud_smart"
    # untouched defaults survive
    assert cfg.safety.max_steps_per_task == 25


def test_missing_required_tier_rejected(tmp_path):
    p = tmp_path / "config.yaml"
    p.write_text(
        "models:\n  tiers:\n    local_fast: { backend: ollama, model: x }\n",
        encoding="utf-8",
    )
    with pytest.raises(Exception, match="cloud_smart"):
        load_config(p)


def test_secrets_from_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text("OPENROUTER_API_KEY=sk-or-test123\n", encoding="utf-8")
    secrets = load_secrets(env)
    assert secrets.openrouter_api_key == "sk-or-test123"


def test_example_config_parses():
    from pathlib import Path

    example = Path(__file__).parent.parent / "config" / "config.example.yaml"
    cfg = load_config(example)
    assert cfg.models.tiers["local_fast"].model.startswith("qwen2.5")
    assert cfg.safety.kill_switch_hotkey == "<ctrl>+<alt>+<space>"
