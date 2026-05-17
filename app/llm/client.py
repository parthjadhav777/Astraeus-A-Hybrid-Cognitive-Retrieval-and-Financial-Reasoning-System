import os
from typing import Any, Optional

try:
    import google.generativeai as genai
except ImportError:  # pragma: no cover
    genai = None


class GeminiClient:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        from app.config import GEMINI_MODEL

        model = model or GEMINI_MODEL
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("A Gemini API key is required. Set GOOGLE_API_KEY in your environment.")
        if genai is None:
            raise ImportError("google-generativeai is required for Gemini integration.")
        genai.configure(api_key=self.api_key)
        self.model_name = model
        self._model = genai.GenerativeModel(self.model_name)

    def generate(self, prompt: str, max_output_tokens: int = 512, temperature: float = 0.2) -> str:
        import time

        try:
            from google.api_core import exceptions as google_exceptions
        except ImportError:
            google_exceptions = None

        last_exc = None
        for attempt in range(4):
            try:
                response = self._model.generate_content(
                    prompt,
                    generation_config={
                        "max_output_tokens": max_output_tokens,
                        "temperature": temperature,
                    },
                )
                return self._extract_text(response)
            except Exception as exc:
                last_exc = exc
                msg = str(exc).lower()
                retryable = "429" in msg or "quota" in msg or "resource_exhausted" in msg
                if google_exceptions and isinstance(exc, google_exceptions.ResourceExhausted):
                    retryable = True
                if retryable and attempt < 3:
                    time.sleep(15 * (attempt + 1))
                    continue
                raise
        raise last_exc

    @staticmethod
    def _extract_text(response: Any) -> str:
        if response is None:
            return ""
        if hasattr(response, "text") and response.text:
            return response.text
        candidates = getattr(response, "candidates", None) or []
        texts = []
        for candidate in candidates:
            content = getattr(candidate, "content", None)
            if not content:
                continue
            for part in getattr(content, "parts", []) or []:
                text = getattr(part, "text", None)
                if text:
                    texts.append(text)
        return "".join(texts).strip()
