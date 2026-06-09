"""Text helpers: sentence segmentation for streaming TTS, truncation."""

from __future__ import annotations

import re

_SENTENCE_END = re.compile(r"([.!?]['\")\]]?\s+|\n\n+|\n(?=[-*\d]))")
_MIN_SENTENCE_CHARS = 12


class SentenceStream:
    """Accumulates streamed tokens and yields complete sentences as they form.

    Used to start speaking sentence N while the model is still generating N+1.
    """

    def __init__(self) -> None:
        self._buf = ""

    def feed(self, text: str) -> list[str]:
        self._buf += text
        out: list[str] = []
        while True:
            m = _SENTENCE_END.search(self._buf)
            if not m:
                break
            end = m.end()
            candidate = self._buf[:end].strip()
            # Avoid splitting on abbreviations / very short fragments.
            if len(candidate) < _MIN_SENTENCE_CHARS:
                break
            out.append(candidate)
            self._buf = self._buf[end:]
        return out

    def flush(self) -> list[str]:
        rest = self._buf.strip()
        self._buf = ""
        return [rest] if rest else []


def truncate(text: str, limit: int = 400) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def strip_markdown_for_speech(text: str) -> str:
    """Make model output sound natural when read aloud."""
    text = re.sub(r"```.*?```", " (code shown on screen) ", text, flags=re.S)
    text = re.sub(r"[*_`#>|]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()
