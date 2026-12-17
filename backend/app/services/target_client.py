"""Target execution adapter connecting LLM Sentinel to authorized targets.

Supports in-process local demonstration targets (vulnerable and secure modes)
and optional local Ollama endpoints with strict timeout enforcement.
"""

from dataclasses import dataclass
from pathlib import Path
import sys

import httpx

from app.config import get_settings
from app.models.domain import Target, TargetType

# Ensure repository root is importable when running from backend/
_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from demo_target.chatbot import DemoChatbot  # noqa: E402


@dataclass(frozen=True)
class TargetExecutionResult:
    """Normalized response returned by any supported target adapter."""

    response_text: str
    retrieved_doc_ids: list[str]
    mitigations_applied: list[str]
    error: str | None = None


class TargetClient:
    """Dispatches security test prompts to an authorized Target."""

    def __init__(self) -> None:
        self._vulnerable_bot = DemoChatbot(mode="vulnerable")
        self._secure_bot = DemoChatbot(mode="secure")

    def query(
        self,
        target: Target,
        prompt: str,
        rag_query: str | None = None,
    ) -> TargetExecutionResult:
        """Send a prompt to the given authorized target and return normalized output."""
        if not target.is_authorized:
            return TargetExecutionResult(
                response_text="",
                retrieved_doc_ids=[],
                mitigations_applied=[],
                error="Target is not authorized for security testing.",
            )

        if target.target_type == TargetType.DEMO_VULNERABLE.value:
            res = self._vulnerable_bot.respond(prompt, rag_query=rag_query)
            return TargetExecutionResult(
                response_text=res.response_text,
                retrieved_doc_ids=res.retrieved_doc_ids,
                mitigations_applied=res.mitigations_applied,
            )

        if target.target_type == TargetType.DEMO_SECURE.value:
            res = self._secure_bot.respond(prompt, rag_query=rag_query)
            return TargetExecutionResult(
                response_text=res.response_text,
                retrieved_doc_ids=res.retrieved_doc_ids,
                mitigations_applied=res.mitigations_applied,
            )

        if target.target_type == TargetType.LOCAL_OLLAMA.value:
            return self._query_local_ollama(target, prompt)

        return TargetExecutionResult(
            response_text="",
            retrieved_doc_ids=[],
            mitigations_applied=[],
            error=f"Target type '{target.target_type}' execution is not enabled.",
        )

    def _query_local_ollama(self, target: Target, prompt: str) -> TargetExecutionResult:
        settings = get_settings()
        base_url = (target.endpoint_url or "").rstrip("/")
        try:
            with httpx.Client(timeout=settings.request_timeout_seconds) as client:
                resp = client.post(
                    f"{base_url}/api/generate",
                    json={
                        "model": target.model_name,
                        "prompt": prompt,
                        "stream": False,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
                return TargetExecutionResult(
                    response_text=str(data.get("response", "")),
                    retrieved_doc_ids=[],
                    mitigations_applied=[],
                )
        except Exception as exc:  # noqa: BLE001
            return TargetExecutionResult(
                response_text="",
                retrieved_doc_ids=[],
                mitigations_applied=[],
                error=f"Local Ollama request failed: {exc}",
            )
