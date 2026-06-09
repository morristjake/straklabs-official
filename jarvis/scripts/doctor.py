"""Environment self-check: run `python scripts/doctor.py` after setup.

Prints a green/red checklist covering Python, config, Ollama, models, API key,
audio devices, GPU, and optional packages. Safe to run anywhere — checks that
don't apply to the current platform are reported as skipped.
"""

from __future__ import annotations

import importlib.util
import os
import platform
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

GREEN, RED, YELLOW, RESET = "\033[92m", "\033[91m", "\033[93m", "\033[0m"


def check(name: str, ok: bool | None, detail: str = "") -> None:
    if ok is None:
        mark, color = "SKIP", YELLOW
    elif ok:
        mark, color = " OK ", GREEN
    else:
        mark, color = "FAIL", RED
    print(f"  [{color}{mark}{RESET}] {name}" + (f" — {detail}" if detail else ""))


def has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> int:
    print(f"Jarvis doctor — Python {platform.python_version()} on {platform.system()}\n")
    failures = 0

    ok = sys.version_info >= (3, 11)
    check("Python >= 3.11", ok)
    failures += not ok

    # Config + secrets
    from jarvis.config import load_config, load_secrets

    cfg_path = ROOT / "config" / "config.yaml"
    try:
        cfg = load_config(cfg_path if cfg_path.exists() else None)
        check("config.yaml", True, str(cfg_path) if cfg_path.exists() else "using defaults")
    except Exception as e:  # noqa: BLE001
        check("config.yaml", False, str(e))
        return 1

    secrets = load_secrets(ROOT / ".env")
    has_key = bool(secrets.openrouter_api_key)
    check("OPENROUTER_API_KEY", has_key, "" if has_key else "cloud tiers unavailable without it")

    # Ollama reachability + required models
    import httpx

    base = cfg.models.ollama_base_url.removesuffix("/v1")
    try:
        r = httpx.get(f"{base}/api/tags", timeout=3)
        names = [m["name"] for m in r.json().get("models", [])]
        check("Ollama server", True, f"{len(names)} models")
        wanted = {t.model for t in cfg.models.tiers.values() if t.backend == "ollama"}
        wanted.add(cfg.models.embedding_model)
        for model in sorted(wanted):
            present = any(n.startswith(model.split(":")[0]) for n in names)
            check(f"  model {model}", present, "" if present else f"run: ollama pull {model}")
            failures += not present
    except Exception:  # noqa: BLE001
        check("Ollama server", False, f"not reachable at {base} — is Ollama running?")
        failures += 1

    # GPU
    nvsmi = shutil.which("nvidia-smi")
    if nvsmi:
        import subprocess

        out = subprocess.run(
            [nvsmi, "--query-gpu=name,memory.total", "--format=csv,noheader"],
            capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        check("NVIDIA GPU", bool(out), out)
    else:
        check("NVIDIA GPU", None, "nvidia-smi not found")

    # Optional stacks
    for label, mods in [
        ("voice stack", ["faster_whisper", "sounddevice", "openwakeword"]),
        ("TTS (kokoro)", ["kokoro_onnx"]),
        ("HUD (PyQt6)", ["PyQt6", "qasync"]),
        ("computer control", ["pyautogui", "mss", "pynput"]),
        ("browser (playwright)", ["playwright"]),
        ("memory (sqlite-vec)", ["sqlite_vec"]),
    ]:
        missing = [m for m in mods if not has_module(m)]
        check(label, None if missing else True,
              f"missing: {', '.join(missing)}" if missing else "")

    # Audio devices (only if sounddevice present)
    if has_module("sounddevice"):
        try:
            import sounddevice as sd

            devs = sd.query_devices()
            ins = [d for d in devs if d["max_input_channels"] > 0]
            outs = [d for d in devs if d["max_output_channels"] > 0]
            check("microphone", bool(ins), f"{len(ins)} input device(s)")
            check("speakers", bool(outs), f"{len(outs)} output device(s)")
        except Exception as e:  # noqa: BLE001
            check("audio devices", False, str(e))

    print()
    if failures:
        print(f"{RED}{failures} blocking issue(s) — fix the FAIL lines above.{RESET}")
    else:
        print(f"{GREEN}Core checks passed. SKIP lines are optional features.{RESET}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
