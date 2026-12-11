"""Google Gemini API client wrapper and canonical/non-canonical safety contracts."""

from typing import Optional

from app.core.config import get_settings
from app.models.enums import ContentCategory

NON_CANONICAL_DISCLAIMER = (
    "NON-CANONICAL WHAT-IF SCENARIO — This is an AI-generated hypothetical "
    "and is not part of the original novel."
)


class AIConfigurationError(RuntimeError):
    """Raised when an AI feature is invoked without a configured Gemini API key."""


class GeminiService:
    """Centralized Gemini API integration enforcing NovelNest's three-tier content rules.

    All AI outputs are explicitly classified as either `DRAFT` (editable author suggestions
    that never overwrite manuscript text automatically) or `NON_CANONICAL` (what-if
    scenarios, character roleplay, and alternative endings). AI never mutates `CANONICAL`
    published editions.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Optional[object] = None

    @property
    def is_configured(self) -> bool:
        return self.settings.ai_configured

    def get_client(self):
        """Lazily initialize the official Google GenAI SDK client."""
        if not self.is_configured:
            raise AIConfigurationError(
                "GEMINI_API_KEY is not configured. Set GEMINI_API_KEY in your .env file."
            )
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self.settings.gemini_api_key)
        return self._client

    def generate_text(
        self,
        *,
        prompt: str,
        system_instruction: str,
        target_category: ContentCategory,
    ) -> dict[str, str]:
        """Execute a Gemini generation call while enforcing content category isolation."""
        if target_category == ContentCategory.CANONICAL:
            raise ValueError(
                "AI services are prohibited from generating or mutating CANONICAL records directly."
            )

        client = self.get_client()
        response = client.models.generate_content(
            model=self.settings.gemini_text_model,
            contents=prompt,
            config={"system_instruction": system_instruction},
        )
        text = (response.text or "").strip()
        return {
            "content": text,
            "content_category": target_category.value,
            "disclaimer": (
                NON_CANONICAL_DISCLAIMER
                if target_category == ContentCategory.NON_CANONICAL
                else ""
            ),
        }
