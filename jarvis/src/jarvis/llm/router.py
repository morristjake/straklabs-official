"""Model router — differentiator #1.

Picks a tier (local_fast / cloud_smart / cloud_vision / local_vision) per
agent-loop iteration using cheap heuristics: user override, privacy pins,
task signals, and an escalation ladder fed by observed failures. No
"ask an LLM which LLM to use" overhead.
"""

from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field

from jarvis.config import JarvisConfig
from jarvis.events import EventBus, ModelEscalated

# Things that look like credentials pin a task to local models.
_SECRET_PATTERNS = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|ghp_[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})"
)

_LOCAL_HINTS = re.compile(r"\b(keep (this|it) local|locally only|don'?t use (the )?cloud|offline)\b", re.I)
_CLOUD_HINTS = re.compile(r"\b(use (the )?cloud|use claude|use the big model|best model)\b", re.I)


@dataclass
class TaskSignals:
    """Mutable per-task routing state, owned by the agent loop."""

    text: str = ""
    touched_paths: list[str] = field(default_factory=list)
    needs_vision: bool = False
    plan_steps: int = 1
    context_tokens: int = 0
    consecutive_malformed: int = 0
    consecutive_failed_steps: int = 0
    user_override: str | None = None  # "local" | "cloud" | explicit tier name
    escalated: bool = False


@dataclass(frozen=True)
class Route:
    tier: str
    backend: str
    model: str


class ModelRouter:
    def __init__(self, cfg: JarvisConfig, bus: EventBus, cloud_available: bool) -> None:
        self._cfg = cfg
        self._bus = bus
        self._cloud_available = cloud_available

    # ---------------------------------------------------------------- signals
    def prepare(self, signals: TaskSignals) -> None:
        """Derive override/privacy state from the task text once, up front."""
        if signals.user_override is None:
            if _LOCAL_HINTS.search(signals.text):
                signals.user_override = "local"
            elif _CLOUD_HINTS.search(signals.text):
                signals.user_override = "cloud"

    def is_privacy_pinned(self, signals: TaskSignals) -> bool:
        if _SECRET_PATTERNS.search(signals.text):
            return True
        for path in signals.touched_paths:
            norm = path.replace("\\", "/")
            for pattern in self._cfg.routing.local_only_globs:
                if fnmatch.fnmatch(norm, pattern):
                    return True
        return False

    def note_malformed_call(self, signals: TaskSignals) -> None:
        signals.consecutive_malformed += 1

    def note_failed_step(self, signals: TaskSignals) -> None:
        signals.consecutive_failed_steps += 1

    def note_success(self, signals: TaskSignals) -> None:
        signals.consecutive_malformed = 0
        signals.consecutive_failed_steps = 0

    # ------------------------------------------------------------------- pick
    def pick(self, signals: TaskSignals) -> Route:
        tier = self._pick_tier(signals)
        t = self._cfg.models.tiers[tier]
        return Route(tier=tier, backend=t.backend, model=t.model)

    def _pick_tier(self, signals: TaskSignals) -> str:
        r = self._cfg.routing
        privacy = self.is_privacy_pinned(signals) or signals.user_override == "local"

        if signals.user_override in self._cfg.models.tiers:
            return signals.user_override

        if signals.needs_vision:
            if privacy or not self._cloud_available:
                return "local_vision" if "local_vision" in self._cfg.models.tiers else "local_fast"
            return "cloud_vision"

        if privacy or not self._cloud_available:
            return "local_fast"

        if signals.user_override == "cloud":
            return "cloud_smart"

        # Escalation ladder: repeated local failures push the task to cloud.
        if not signals.escalated and (
            signals.consecutive_malformed >= r.escalate_after_malformed_calls
            or signals.consecutive_failed_steps >= r.escalate_after_failed_steps
        ):
            signals.escalated = True
            reason = (
                "malformed tool calls"
                if signals.consecutive_malformed >= r.escalate_after_malformed_calls
                else "failed computer-use steps"
            )
            self._bus.publish(
                ModelEscalated(from_tier="local_fast", to_tier="cloud_smart", reason=reason)
            )
        if signals.escalated:
            return "cloud_smart"

        # Task-shape signals that warrant cloud from the start.
        if signals.plan_steps >= r.cloud_min_plan_steps:
            return "cloud_smart"
        if signals.context_tokens > r.local_context_limit_tokens:
            return "cloud_smart"

        return r.default_tier
