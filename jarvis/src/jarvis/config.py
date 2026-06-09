"""Typed configuration: config.yaml for behavior, .env / environment for secrets."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class TierConfig(BaseModel):
    backend: Literal["ollama", "openrouter"]
    model: str


DEFAULT_TIERS: dict[str, TierConfig] = {
    "local_fast": TierConfig(backend="ollama", model="qwen2.5:7b-instruct-q4_K_M"),
    "local_vision": TierConfig(backend="ollama", model="moondream"),
    "cloud_smart": TierConfig(backend="openrouter", model="anthropic/claude-sonnet-4.5"),
    "cloud_vision": TierConfig(backend="openrouter", model="qwen/qwen2.5-vl-72b-instruct"),
}


class ModelsConfig(BaseModel):
    tiers: dict[str, TierConfig] = Field(default_factory=lambda: dict(DEFAULT_TIERS))
    ollama_base_url: str = "http://localhost:11434/v1"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    embedding_model: str = "nomic-embed-text"

    @field_validator("tiers")
    @classmethod
    def _require_core_tiers(cls, v: dict[str, TierConfig]) -> dict[str, TierConfig]:
        missing = {"local_fast", "cloud_smart"} - v.keys()
        if missing:
            raise ValueError(f"models.tiers missing required tiers: {sorted(missing)}")
        return v


class RoutingConfig(BaseModel):
    default_tier: str = "local_fast"
    # Escalation ladder thresholds (consecutive failures before going to cloud).
    escalate_after_malformed_calls: int = 2
    escalate_after_failed_steps: int = 2
    # Task signals that route straight to cloud_smart.
    cloud_min_plan_steps: int = 4
    local_context_limit_tokens: int = 8192
    # Privacy pins: prompts/files matching these globs never leave the machine.
    local_only_globs: list[str] = Field(
        default_factory=lambda: ["**/.ssh/**", "**/secrets/**", "**/*.env", "**/.env*"]
    )


class STTConfig(BaseModel):
    model: str = "small.en"
    device: Literal["cpu", "cuda"] = "cpu"
    compute_type: str = "int8"
    vad_silence_ms: int = 700


class TTSConfig(BaseModel):
    engine: Literal["kokoro", "edge", "none"] = "kokoro"
    voice: str = "am_michael"
    edge_voice: str = "en-US-GuyNeural"
    speed: float = 1.0


class WakeWordConfig(BaseModel):
    enabled: bool = True
    model: str = "hey_jarvis"
    threshold: float = 0.5


class VoiceConfig(BaseModel):
    enabled: bool = True
    stt: STTConfig = Field(default_factory=STTConfig)
    tts: TTSConfig = Field(default_factory=TTSConfig)
    wakeword: WakeWordConfig = Field(default_factory=WakeWordConfig)
    sample_rate: int = 16000
    push_to_talk_hotkey: str = "<ctrl>+<alt>+j"


class SafetyConfig(BaseModel):
    confirm_timeout_s: float = 15.0
    dry_run: bool = False
    kill_switch_hotkey: str = "<ctrl>+<alt>+<space>"
    max_steps_per_task: int = 25
    max_minutes_per_task: float = 5.0
    # Deny wins over allow everywhere.
    blocked_path_globs: list[str] = Field(
        default_factory=lambda: ["**/.ssh/**", "**/jarvis_audit*", "**/AppData/**/Credentials/**"]
    )
    blocked_url_patterns: list[str] = Field(
        default_factory=lambda: ["*bank*", "*paypal.com*", "*1password*", "*lastpass*"]
    )
    blocked_window_patterns: list[str] = Field(
        default_factory=lambda: ["*password*", "*1Password*", "*KeePass*", "*Bitwarden*"]
    )
    blocked_process_patterns: list[str] = Field(default_factory=list)
    # Workspace where file writes are T1 instead of T2.
    workspace_dir: str = "~/JarvisWorkspace"
    # Intent words in computer-use targets that force confirmation.
    confirm_intent_patterns: list[str] = Field(
        default_factory=lambda: ["send", "submit", "purchase", "buy", "pay", "login", "sign in",
                                 "delete", "order"]
    )


class MemoryConfig(BaseModel):
    db_path: str = "~/.jarvis/memory.db"
    top_k: int = 5
    auto_capture: bool = True


class HudConfig(BaseModel):
    enabled: bool = True
    opacity: float = 0.92
    width: int = 420
    anchor: Literal["top-right", "top-left", "bottom-right", "bottom-left"] = "top-right"


class WebConfig(BaseModel):
    search_provider: Literal["duckduckgo", "brave", "searxng"] = "duckduckgo"
    searxng_url: str = ""
    browser_profile_dir: str = "~/.jarvis/browser"
    browser_headless: bool = False


class Secrets(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openrouter_api_key: str = ""
    brave_api_key: str = ""


class JarvisConfig(BaseModel):
    models: ModelsConfig = Field(default_factory=ModelsConfig)
    routing: RoutingConfig = Field(default_factory=RoutingConfig)
    voice: VoiceConfig = Field(default_factory=VoiceConfig)
    safety: SafetyConfig = Field(default_factory=SafetyConfig)
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    hud: HudConfig = Field(default_factory=HudConfig)
    web: WebConfig = Field(default_factory=WebConfig)
    data_dir: str = "~/.jarvis"

    @property
    def data_path(self) -> Path:
        return Path(self.data_dir).expanduser()


def load_config(yaml_path: str | os.PathLike | None = None) -> JarvisConfig:
    """Load config.yaml (all keys optional) and validate. Missing file -> defaults."""
    data: dict = {}
    if yaml_path is not None:
        p = Path(yaml_path)
        if p.exists():
            data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    return JarvisConfig.model_validate(data)


def load_secrets(env_file: str | os.PathLike | None = None) -> Secrets:
    if env_file is not None and Path(env_file).exists():
        return Secrets(_env_file=str(env_file))  # type: ignore[call-arg]
    return Secrets()
