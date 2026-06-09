# Jarvis

Personal voice AI assistant for Windows: local models (Ollama, RTX 2070-friendly)
with automatic cloud escalation, wake word + text interface, and UIA-first
computer control with safety rails.

**Status: in development.** See [PLAN.md](PLAN.md) for architecture, milestone
status, and how to continue the build.

## Quick start (dev, any OS)

```bash
cd jarvis
uv venv .venv
uv pip install -e ".[dev,memory]"
.venv/bin/python -m pytest tests/ -q   # Windows: .venv\Scripts\python -m pytest tests/ -q
python scripts/doctor.py               # environment self-check
```

## Quick start (full experience, Windows)

1. Install [Ollama for Windows](https://ollama.com/download), then:
   `ollama pull qwen2.5:7b-instruct-q4_K_M && ollama pull nomic-embed-text && ollama pull moondream`
2. `uv pip install -e ".[dev,memory,voice,windows,hud,browser]"`
3. Copy `config/.env.example` → `.env` and add your API key (OpenRouter by default;
   any OpenAI-compatible provider works via `config.yaml`).
4. Copy `config/config.example.yaml` → `config/config.yaml` and tweak to taste.
5. `python scripts/doctor.py` until everything's green, then `python -m jarvis`.

Environment variables worth setting: `OLLAMA_KEEP_ALIVE=30m`,
`OLLAMA_MAX_LOADED_MODELS=1` (keeps the chat model hot in 8GB VRAM).

## Safety

Computer control ships with risk tiers (read-only → confirm-required → blocked),
a global kill switch (`Ctrl+Alt+Space`), an append-only audit log, and a dry-run
mode. Password managers and banking sites are blocked by default in
`config.example.yaml`.
