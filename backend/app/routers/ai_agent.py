"""
routers/ai_agent.py
===================
RuSank Labs — Google Gemini AI Engine Controller
--------------------------------------------------
Endpoints
  GET   /api/ai/status              — check Gemini API key configuration status
  POST  /api/ai/chat                — interactive recipe Q&A chatbot
  POST  /api/ai/import-transcript   — extract a structured recipe from a
                                      social media video transcript (TikTok /
                                      Instagram / YouTube)
  POST  /api/ai/photo-to-recipe     — parse a base64-encoded image of a
                                      handwritten or printed recipe card
                                      using Gemini 1.5 Flash vision capabilities

Gemini API integration
  All endpoints route to the official Google Gemini API REST endpoints.
  Default model: gemini-1.5-flash       (override: GEMINI_MODEL env)
  API Key source: GEMINI_API_KEY env / loaded from local .env

Graceful degradation
  If the Gemini API Key is missing, every endpoint returns ``503 Service Unavailable``
  with a detailed message directing the operator on how to set the environment variable.

Timeout policy
  Text chat / transcript import: 60 s (Gemini API in the cloud is extremely fast)
  Vision / photo-to-recipe:      90 s (handles image processing and structure parsing)
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Literal

import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.models import User
from app.routers.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Agent"])

# ---------------------------------------------------------------------------
# Load .env file dynamically to allow runtime configuration updates
# ---------------------------------------------------------------------------
_ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
_ENV_FILE = _ROOT_DIR / ".env"

def get_gemini_api_key() -> str | None:
    """Read the Gemini API key dynamically from the environment or .env file."""
    if _ENV_FILE.exists():
        try:
            with open(_ENV_FILE, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        os.environ[k.strip()] = v.strip().strip("'\"")
        except Exception as exc:
            logger.warning("Failed to parse .env file: %s", exc)
    return os.getenv("GEMINI_API_KEY")

GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

_CHAT_TIMEOUT: float = 60.0
_VISION_TIMEOUT: float = 90.0

# System prompt injected at the start of every chat conversation.
# Provides the model with RuSank Labs domain context.
_CHAT_SYSTEM_PROMPT: str = (
    "You are SousAI, the premium, context-aware culinary co-pilot for RuSank Labs. "
    "an Intelligent Recipe Discovery & Pantry Management Platform. "
    "Help users with recipe suggestions, ingredient substitutions, cooking "
    "techniques, nutritional information, and pantry management tips. "
    "Be concise, friendly, and accurate. When asked about a specific recipe, "
    "provide structured advice including prep time, cooking steps, and tips."
)

_TRANSCRIPT_SYSTEM_PROMPT: str = (
    "You are a culinary data extraction AI. Your task is to parse a social "
    "media video transcript (from TikTok, Instagram Reels, or YouTube Shorts) "
    "and extract a structured recipe from it.\n\n"
    "Return ONLY a valid JSON object — no prose, no markdown fences — "
    "with this exact schema:\n"
    "{\n"
    '  "title": "string",\n'
    '  "cooking_time": <integer minutes>,\n'
    '  "servings": <integer>,\n'
    '  "difficulty": "easy" | "medium" | "hard",\n'
    '  "category_badges": ["string", ...],\n'
    '  "instructions_json": ["step 1 string", "step 2 string", ...],\n'
    '  "ingredients": [\n'
    '    {"item_name": "string", "quantity": <float>, "unit": "string"},\n'
    "    ...\n"
    "  ]\n"
    "}\n\n"
    "If a field cannot be determined from the transcript, use a sensible "
    "default (e.g. cooking_time=30, servings=2, difficulty=\"medium\")."
)

_PHOTO_SYSTEM_PROMPT: str = (
    "You are an OCR and culinary data extraction AI. Your task is to read "
    "a recipe from the provided image — which may be handwritten, printed, "
    "or photographed from a cookbook — and extract it as structured data.\n\n"
    "Return ONLY a valid JSON object with the same schema as the transcript "
    "extractor: title, cooking_time, servings, difficulty, category_badges, "
    "instructions_json, and ingredients (each with item_name, quantity, unit)."
)


# ===========================================================================
# Pydantic schemas
# ===========================================================================

class ChatMessage(BaseModel):
    """A single message in a multi-turn conversation."""

    role: Literal["user", "assistant", "system"]
    content: str = Field(..., min_length=1)


class RecipeContext(BaseModel):
    title: str
    ingredients: list[str]
    instructions: list[str]

class ChatRequest(BaseModel):
    """
    POST /ai/chat body.
    """
    user_message: str = Field(..., description="The user's latest message.")
    messages: list[ChatMessage] = Field(
        default_factory=list, description="Conversation history."
    )
    recipe_context: RecipeContext | None = Field(
        default=None,
        description="Detailed recipe context object."
    )


class ChatResponse(BaseModel):
    """Response from the chatbot endpoint."""

    reply: str
    model: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


class TranscriptImportRequest(BaseModel):
    """POST /ai/import-transcript body."""

    transcript: str = Field(
        ...,
        min_length=50,
        description=(
            "Raw text transcript of a cooking video from TikTok, "
            "Instagram Reels, or YouTube Shorts."
        ),
    )
    source_url: str | None = Field(
        default=None, description="Optional URL of the original video."
    )


class PhotoToRecipeRequest(BaseModel):
    """
    POST /ai/photo-to-recipe body.

    ``image_base64``
        Base64-encoded image data (JPEG or PNG). Send only the raw
        encoded bytes string.
    """

    image_base64: str = Field(
        ..., min_length=100, description="Base64-encoded JPEG or PNG image."
    )
    hint: str | None = Field(
        default=None,
        max_length=256,
        description=(
            "Optional free-text hint about the recipe, e.g. "
            "'This is a handwritten card for my grandmother's baklava.'"
        ),
    )


class OllamaStatus(BaseModel):
    """Response payload for GET /ai/status (remains backward compatible)."""

    available: bool
    base_url: str
    text_model: str
    vision_model: str
    detail: str


# ===========================================================================
# Gemini HTTP helpers
# ===========================================================================

def _gemini_missing_error() -> HTTPException:
    """Build a 503 with an actionable message when the API key is not configured."""
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail=(
            "Google Gemini API Key is not configured. "
            "Please create a '.env' file in the project root directory and add: "
            "GEMINI_API_KEY='your_api_key_here' "
            "or set the GEMINI_API_KEY environment variable in your terminal before launching."
        ),
    )


async def _post_gemini_generate(
    contents: list[dict],
    system_instruction: str | None = None,
    response_mime_type: str | None = None,
    timeout: float = 60.0,
) -> dict:
    """
    Send a non-streaming content generation request to the Gemini API REST endpoint.

    Raises ``HTTPException 503`` when API Key is missing or service is down.
    Raises ``HTTPException 502`` when API returns a non-200 status.
    """
    api_key = get_gemini_api_key()
    if not api_key:
        raise _gemini_missing_error()

    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    
    payload = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
        }
    }
    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [{"text": system_instruction}]
        }
    if response_mime_type:
        payload["generationConfig"]["responseMimeType"] = response_mime_type

    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            response = await client.post(
                url, 
                json=payload, 
                headers={"Content-Type": "application/json"}
            )
        except httpx.ConnectError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Gemini API endpoint is unreachable. Underlying error: {exc}",
            ) from exc
        except httpx.TimeoutException as exc:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Gemini API request timed out after {timeout}s.",
            ) from exc

    if response.status_code != 200:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=(
                f"Gemini API returned HTTP {response.status_code}: "
                f"{response.text[:256]}"
            ),
        )

    return response.json()


# ===========================================================================
# Endpoints
# ===========================================================================

@router.get(
    "/status",
    response_model=OllamaStatus,
    summary="Health-check the Gemini API setup status.",
)
async def ollama_status() -> OllamaStatus:
    """
    Checks if the GEMINI_API_KEY is configured in the environment.
    Returns ``available: true`` when configured, ``false`` otherwise.
    Provides diagnostic detail for operator visibility.
    """
    api_key = get_gemini_api_key()
    available = bool(api_key)
    detail = (
        "Google Gemini API is configured and ready."
        if available
        else "Google Gemini API Key is missing. Check your .env file."
    )
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    return OllamaStatus(
        available=available,
        base_url="https://generativelanguage.googleapis.com",
        text_model=model,
        vision_model=model,
        detail=detail,
    )


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Interactive recipe Q&A chatbot powered by Google Gemini.",
)
async def chat(
    body: ChatRequest,
    current_user: User = Depends(get_current_user),
) -> ChatResponse:
    """
    **Authentication required.**

    Send a multi-turn conversation to the Gemini 1.5 Flash cloud model.

    **Client-side state management**

    The backend is stateless. The frontend must replay the full conversation history.
    """
    # Translate OpenAI-style/Ollama roles to Gemini API roles (assistant -> model)
    contents: list[dict] = []
    for m in body.messages:
        # Map role
        role = "model" if m.role == "assistant" else "user"
        contents.append({
            "role": role,
            "parts": [{"text": m.content}]
        })
        
    # Append the latest user message
    contents.append({
        "role": "user",
        "parts": [{"text": body.user_message}]
    })

    logger.debug(
        "Chat request: user_id=%s turns=%d model=%s",
        current_user.id,
        len(body.messages) + 1,
        GEMINI_MODEL,
    )

    system_instruction = _CHAT_SYSTEM_PROMPT
    if body.recipe_context:
        context_str = json.dumps(body.recipe_context.model_dump(), indent=2)
        system_instruction += (
            f"\n\nCURRENT RECIPE CONTEXT:\n{context_str}\n\n"
            "You are currently assisting the user while they are viewing the recipe detailed above. "
            "Even if the UI is blurred or out of focus, you must immediately recognize this specific dish "
            "and generate responses strictly tailored to its ingredients, quantities, technique optimizations, "
            "or custom presentation adjustments. Base all specific recommendations on the provided context."
        )

    data = await _post_gemini_generate(
        contents=contents,
        system_instruction=system_instruction,
        timeout=_CHAT_TIMEOUT,
    )

    try:
        reply_content: str = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError) as exc:
        logger.error("Failed to parse Gemini response: %s, payload: %s", exc, data)
        reply_content = "I could not generate a response. Please try again."

    usage = data.get("usageMetadata", {})

    return ChatResponse(
        reply=reply_content,
        model=GEMINI_MODEL,
        prompt_tokens=usage.get("promptTokenCount"),
        completion_tokens=usage.get("candidatesTokenCount"),
    )


@router.post(
    "/import-transcript",
    summary="Extract a structured recipe from a cooking video transcript using Gemini.",
)
async def import_transcript(
    body: TranscriptImportRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    """
    **Authentication required.**

    Send a transcript block to Gemini 1.5 Flash and extract a structured JSON recipe.
    Uses Gemini's native structured JSON MimeType support for 100% structural fidelity.
    """
    user_content = (
        f"Transcript source: {body.source_url or 'not provided'}\n\n"
        f"Transcript text:\n{body.transcript}"
    )

    contents = [
        {
            "role": "user",
            "parts": [{"text": user_content}]
        }
    ]

    logger.info(
        "Transcript import: user_id=%s chars=%d model=%s",
        current_user.id,
        len(body.transcript),
        GEMINI_MODEL,
    )

    data = await _post_gemini_generate(
        contents=contents,
        system_instruction=_TRANSCRIPT_SYSTEM_PROMPT,
        response_mime_type="application/json",
        timeout=_CHAT_TIMEOUT,
    )

    try:
        raw_reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        parsed_recipe: dict = json.loads(raw_reply)
    except Exception as exc:
        logger.error("Failed to parse structured recipe from Gemini: %s", exc)
        raw_reply = ""
        parsed_recipe = {}

    return {
        "source_url": body.source_url,
        "model": GEMINI_MODEL,
        "raw_reply": raw_reply,
        "structured_recipe": parsed_recipe,
        "import_ready": bool(parsed_recipe.get("title")),
    }


@router.post(
    "/photo-to-recipe",
    summary="Parse a recipe image into structured data using Gemini 1.5 Flash.",
)
async def photo_to_recipe(
    body: PhotoToRecipeRequest,
    current_user: User = Depends(get_current_user),
) -> dict:
    """
    **Authentication required.**

    Upload a base64 image of a recipe page/card.
    Gemini 1.5 Flash parses the image and outputs structured JSON natively.
    """
    hint_text = f"\n\nAdditional context: {body.hint}" if body.hint else ""
    
    # Detect basic image mime type from base64 signature
    mime_type = "image/jpeg"
    if body.image_base64.startswith("iVBORw0KGgo"):
        mime_type = "image/png"
    elif body.image_base64.startswith("R0lGODlh"):
        mime_type = "image/gif"
    elif body.image_base64.startswith("UklGR"):
        mime_type = "image/webp"

    contents = [
        {
            "role": "user",
            "parts": [
                {"text": f"Please extract the recipe from this image.{hint_text}"},
                {
                    "inlineData": {
                        "mimeType": mime_type,
                        "data": body.image_base64
                    }
                }
            ]
        }
    ]

    logger.info(
        "Photo-to-recipe: user_id=%s image_b64_len=%d model=%s",
        current_user.id,
        len(body.image_base64),
        GEMINI_MODEL,
    )

    data = await _post_gemini_generate(
        contents=contents,
        system_instruction=_PHOTO_SYSTEM_PROMPT,
        response_mime_type="application/json",
        timeout=_VISION_TIMEOUT,
    )

    try:
        raw_reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        parsed_recipe: dict = json.loads(raw_reply)
    except Exception as exc:
        logger.error("Failed to parse structured recipe from photo using Gemini: %s", exc)
        raw_reply = ""
        parsed_recipe = {}

    return {
        "vision_model": GEMINI_MODEL,
        "raw_reply": raw_reply,
        "structured_recipe": parsed_recipe,
        "import_ready": bool(parsed_recipe.get("title")),
    }
