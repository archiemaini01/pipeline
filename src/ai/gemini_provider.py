"""Google Gemini provider (image editing via "Nano Banana" image models)."""
from __future__ import annotations

import base64
import binascii
import os
from typing import Optional

from .base import AIProvider, ProviderError


class GeminiProvider(AIProvider):
    name = "gemini"
    label = "Google Gemini"
    supports_embeddings = True

    def __init__(self, api_key: Optional[str] = None):
        key = (api_key or "").strip() or os.getenv("GEMINI_API_KEY", "").strip()
        key = key or os.getenv("GOOGLE_API_KEY", "").strip()
        if not key:
            raise ProviderError("GEMINI_API_KEY is not set")
        try:
            from google import genai
        except ImportError as e:  # pragma: no cover
            raise ProviderError("Install the SDK: pip install google-genai") from e
        self._api_key = key
        self.client = genai.Client(api_key=key)
        self.vision_model = os.getenv("GEMINI_VISION_MODEL", "gemini-3.5-flash-lite")
        self.image_model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-nano-banana-3")
        self.embed_model = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")

    def _safe_error(self, error: Exception) -> str:
        return str(error).replace(self._api_key, "[redacted]")

    @staticmethod
    def _interaction_input(prompt: str, image_bytes: bytes) -> list[dict[str, str]]:
        return [
            {"type": "text", "text": prompt},
            {
                "type": "image",
                "data": base64.b64encode(image_bytes).decode("ascii"),
                "mime_type": "image/png",
            },
        ]

    def vision_text(self, prompt: str, image_bytes: bytes) -> str:
        try:
            resp = self.client.interactions.create(
                model=self.vision_model,
                input=self._interaction_input(prompt, image_bytes),
                store=False,
            )
            return resp.output_text or ""
        except Exception as e:
            raise ProviderError(f"Gemini vision call failed: {self._safe_error(e)}") from e

    def edit_image(self, image_bytes: bytes, prompt: str) -> bytes:
        try:
            resp = self.client.interactions.create(
                model=self.image_model,
                input=self._interaction_input(prompt, image_bytes),
                store=False,
            )
        except Exception as e:
            raise ProviderError(f"Gemini image edit failed: {self._safe_error(e)}") from e

        image = resp.output_image
        if image and image.data:
            try:
                return base64.b64decode(image.data, validate=True)
            except (binascii.Error, ValueError) as e:
                raise ProviderError("Gemini returned invalid image data") from e
        reason = resp.output_text or "no image returned (possibly blocked by safety filters)"
        raise ProviderError(f"Gemini did not return an image: {reason}")

    def embed(self, text: str) -> Optional[list[float]]:
        try:
            resp = self.client.models.embed_content(model=self.embed_model, contents=text)
            return list(resp.embeddings[0].values)
        except Exception as e:
            raise ProviderError(f"Gemini embedding failed: {self._safe_error(e)}") from e
