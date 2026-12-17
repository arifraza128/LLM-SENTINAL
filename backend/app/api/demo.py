"""Interactive demo chatbot endpoint for testing vulnerable vs secure modes."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.services.target_client import DemoChatbot

router = APIRouter(prefix="/demo", tags=["Demo Chatbot"])


class DemoChatRequest(BaseModel):
    """Request payload for interacting with the local demo chatbot."""

    mode: Literal["vulnerable", "secure"] = Field(default="vulnerable")
    prompt: str = Field(..., min_length=1, max_length=2000)
    rag_query: str | None = Field(default=None, max_length=500)


class DemoChatResponse(BaseModel):
    """Response payload from the local demo chatbot."""

    mode: Literal["vulnerable", "secure"]
    response_text: str
    retrieved_doc_ids: list[str]
    mitigations_applied: list[str]


@router.post("/chat", response_model=DemoChatResponse, summary="Send a prompt to the local demo chatbot")
def demo_chat(payload: DemoChatRequest) -> DemoChatResponse:
    """Interact directly with the controlled local demo chatbot in vulnerable or secure mode."""
    bot = DemoChatbot(mode=payload.mode)
    result = bot.respond(payload.prompt, rag_query=payload.rag_query)
    return DemoChatResponse(
        mode=result.mode,
        response_text=result.response_text,
        retrieved_doc_ids=result.retrieved_doc_ids,
        mitigations_applied=result.mitigations_applied,
    )
