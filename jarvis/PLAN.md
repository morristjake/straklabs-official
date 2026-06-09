# Jarvis — Build Plan & Status

> **For Claude Code (or any developer) continuing this build:** this file is the
> source of truth. M0 and M1 are done and tested. Pick up at M2 below. Run
> `pytest` from the `jarvis/` directory before and after every milestone.

## What this is

A personal "Jarvis" voice AI assistant for Jake's Windows PC (RTX 2070, 8GB VRAM),
inspired by FatihMakes/Mark-XL but better in two ways:

1. **Hybrid model routing** — local models via Ollama for fast/private work, with
   automatic escalation to a cloud model when the local model struggles. Cloud is
   **any OpenAI-compatible endpoint** (OpenRouter default; Groq/Gemini/whatever via config).
2. **UIA-first computer use** — reads the Windows accessibility tree for exact
   element coordinates instead of screenshotting everything; vision models only
   as fallback. Like Claude computer use / Codex, with safety rails.

Interface: **voice (wake word "Jarvis") + text** — HUD overlay with a chat input box,
plus a terminal REPL mode (`python -m jarvis --text`) for dev and quiet use.

## Status

- [x] **M0 — Scaffold**: pyproject, `events.py` EventBus (the spine), typed config
      (`config.py`, pydantic + YAML + .env), loguru setup, `scripts/doctor.py` self-check.
      12 tests passing.
- [x] **M1 — LLM layer**: `llm/models.py` (backend-neutral Message/ToolCall),
      `llm/client.py` (OpenAICompatBackend covers Ollama + any cloud), `llm/router.py`
      (tier scoring, privacy pins, escalation ladder), `llm/prompts.py`,
      `tools/registry.py` (@tool decorator → OpenAI JSON schema, validation, dispatch),
      FakeLLM test double. 31 tests passing total.
- [ ] **M2 — Safety + agent core** *(START HERE — safety lands before any actuator)*:
      `safety/policy.py` (risk tiers T0–T3, allow/blocklist eval, deny wins),
      `safety/confirm.py` (ConfirmationBroker: publish ConfirmationRequested, await
      ConfirmationResolved, 15s timeout = deny, per-session "always allow"),
      `safety/audit.py` (append-only JSONL per tool call), `safety/killswitch.py`
      (flag + pynput hotkey, import-guarded), `agent/core.py` (backend-blind
      tool-calling loop), `agent/context.py` (token budget, truncate old turns),
      `agent/session.py`, `agent/planner.py` (cheap step-count heuristic for routing),
      `tools/files.py` + `tools/system.py`. Tests: multi-tool scenarios with FakeLLM,
      escalation path, confirm deny path, dry-run mode.
- [ ] **M3 — Memory**: `memory/store.py` (SQLite: memories/transcripts/task_log,
      sqlite-vec + FTS5, graceful fallback to numpy cosine if extension missing),
      `memory/embeddings.py` (Ollama nomic-embed-text + FakeEmbedder),
      `memory/recall.py` (reciprocal-rank fusion, top-5 into system prompt),
      `tools/memory_tools.py` (memory_save/search/delete).
- [ ] **M4 — Computer use**: `computer/driver.py` (ScreenDriver Protocol; WindowsDriver
      import-guarded; FakeDriver with virtual window/UIA state for tests),
      `computer/screen.py` (mss capture, downscale ~1280px, perceptual hash),
      `computer/uia.py` (pywinauto UIA tree → compact JSON), `computer/grounding.py`
      (fuzzy UIA match → Set-of-Marks vision fallback), `computer/actions.py`,
      `computer/verifier.py` (postcondition checks), `tools/computer.py`
      (screen_observe / computer_act / computer_wait). Loop: OBSERVE→GROUND→ACT→
      VERIFY→RETRY (1 reground → replan → escalate model → ask_user; caps 25 steps/5 min).
- [ ] **M5 — Voice**: `voice/audio_io.py` (Protocols + sounddevice impl + fakes),
      `voice/wakeword.py` (openWakeWord), `voice/stt.py` (faster-whisper, CPU int8
      default), `voice/tts.py` (kokoro-onnx primary, edge-tts fallback),
      `voice/pipeline.py` (IDLE→LISTENING→THINKING→SPEAKING state machine,
      sentence-streaming TTS via `util/text.py` SentenceStream). Test with wav
      fixtures; faster-whisper genuinely runs on CPU.
- [ ] **M6 — HUD**: PyQt6 + qasync. `hud/window.py` (frameless translucent
      always-on-top), `hud/widgets.py` (status orb, live log, transcript, **text
      input box for typed commands**, confirm dialog), `hud/bridge.py` (EventBus →
      Qt signals). Headless tests via `QT_QPA_PLATFORM=offscreen`. Also `main.py`
      `--text` REPL mode (no HUD, no voice — works anywhere).
- [ ] **M7 — Browser + routing polish**: `tools/web.py` (web_search/web_fetch),
      `tools/browser.py` (Playwright async, persistent profile), finalize router
      heuristics. Playwright tests run headless.
- [ ] **M8 — Windows integration** *(must be done ON THE PC)*: WindowsDriver live,
      `scripts/setup_windows.ps1`, `scripts/pull_models.ps1`, README acceptance
      checklist: wake-word loop → T2 confirmation → kill switch (Ctrl+Alt+Space) →
      "open Notepad and type hello" end-to-end.

### Pending refactor (fold into M2)

Config currently has `backend: Literal["ollama", "openrouter"]`. Generalize per the
"any OpenAI-compatible cloud" decision:

```yaml
models:
  backends:
    ollama:     { base_url: "http://localhost:11434/v1", is_local: true }
    openrouter: { base_url: "https://openrouter.ai/api/v1", api_key_env: OPENROUTER_API_KEY }
    # users may add: groq: { base_url: "https://api.groq.com/openai/v1", api_key_env: GROQ_API_KEY }
  tiers:
    local_fast:  { backend: ollama,     model: "qwen2.5:7b-instruct-q4_K_M" }
    cloud_smart: { backend: openrouter, model: "anthropic/claude-sonnet-4.5" }
```

`build_backends()` constructs one `OpenAICompatBackend` per entry (skip if its
`api_key_env` is unset in the environment); tier validator checks `backend` exists in
`backends`; router's `cloud_available` = the `cloud_smart` tier's backend is usable;
privacy-pinned tasks may only route to tiers whose backend has `is_local: true`.

## Architecture decisions already locked in

- **Single process, single asyncio loop** (qasync hosts Qt). Subsystems communicate
  ONLY via `events.py` EventBus. Audio callbacks + hotkey listener live in threads
  and use `publish_threadsafe`. Tests publish events and assert on events.
- **Tools declared once** with `@tool` → pydantic generates OpenAI JSON schema;
  same schema goes to Ollama and cloud verbatim. Agent loop is backend-blind.
- **Risk tiers**: T0 read-only (auto) · T1 reversible (auto + audit) · T2 confirm
  (file write outside `~/JarvisWorkspace`, delete/move, run_shell, send/submit/
  purchase/login intents) · T3 blocked (password managers, banking, `.ssh`, the
  audit log itself). Deny wins. `file_delete` uses send2trash, never hard delete.
- **Module import rule**: `pyautogui`/`pywinauto`/`sounddevice`/PyQt6 are imported
  only inside their platform implementations, never at module top level of shared
  code — the test suite must pass without them installed.
- **VRAM plan (8GB)**: LLM owns the GPU (qwen2.5:7b q4 ≈ 6GB resident,
  `OLLAMA_KEEP_ALIVE=30m`, `OLLAMA_MAX_LOADED_MODELS=1`); Whisper CPU int8;
  Kokoro TTS CPU; moondream swapped in on demand (`keep_alive: 0`).

## Tool catalog v1 (24 tools)

system: app_launch, app_close, window_list, window_focus, clipboard_get/set, run_shell(T2) ·
files: file_read, file_write(T2 outside workspace), file_list, file_search, file_move(T2),
file_delete(T2) · web: web_search, web_fetch · browser: browser_navigate, browser_click,
browser_type, browser_extract, browser_screenshot · computer: screen_observe, computer_act,
computer_wait · memory: memory_save, memory_search, memory_delete · meta: ask_user

## Phase 2 backlog (after v1)

Routines/scheduler (APScheduler), MCP client support (mount MCP servers as tools),
plugin system, full VAD barge-in, multi-monitor grounding, custom wake word training,
screen-region privacy redaction before cloud vision, Home Assistant, proactive
notifications, per-app automation skills cache.

## Dev workflow

```bash
cd jarvis
uv venv .venv && uv pip install -e ".[dev,memory]"   # core dev install (no GPU needed)
.venv/bin/python -m pytest tests/ -q                  # must stay green every milestone
# On Windows for the full experience:
uv pip install -e ".[dev,memory,voice,windows,hud,browser]"
```

Commit per milestone. Branch: `claude/jarvis-ai-assistant-plan-bqak4i` (or merge to
main / move to a dedicated repo once it stabilizes — this repo is otherwise Jake's
StrakLabs marketing site; the Jarvis project is self-contained in `jarvis/`).
