import json
import re
from typing import Any, Dict, Optional

from app.prompts.llm_prompts import CLASSIFIER_PROMPT_TEMPLATE
from app.llm.client import GeminiClient
from app.reasoning.query_classifier import QueryClassifier


class GeminiQueryClassifier:
    def __init__(self, llm_client: GeminiClient, fallback: Optional[QueryClassifier] = None):
        self.llm_client = llm_client
        self.fallback = fallback or QueryClassifier()

    def classify(self, query: str) -> Dict[str, Any]:
        prompt = CLASSIFIER_PROMPT_TEMPLATE.format(query=query)
        raw_response = self.llm_client.generate(prompt, max_output_tokens=320, temperature=0.0)
        parsed = self._extract_json(raw_response)
        if not parsed:
            return self.fallback.classify(query)
        return self._normalize_output(parsed, query)

    def _extract_json(self, text: str) -> Optional[Dict[str, Any]]:
        text = text.strip()
        if not text:
            return None

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Search for the first valid JSON object by bracket matching.
        start = text.find("{")
        if start == -1:
            return None

        brace_count = 0
        for idx in range(start, len(text)):
            if text[idx] == "{":
                brace_count += 1
            elif text[idx] == "}":
                brace_count -= 1
                if brace_count == 0:
                    candidate = text[start:idx + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        continue

        # As a fallback, attempt a loose extraction between the first and last braces.
        try:
            cleaned = text.replace("\n", " ")
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1 and end > start:
                return json.loads(cleaned[start:end + 1])
        except json.JSONDecodeError:
            pass

        return None

    def _normalize_output(self, output: Dict[str, Any], query: str = "") -> Dict[str, Any]:
        if "query_type" in output and isinstance(output["query_type"], str):
            output["query_type"] = output["query_type"].strip()
        output.setdefault("entities", [])
        output.setdefault("quarters", [])
        output.setdefault("requires_calculation", False)
        output.setdefault("requires_semantic_context", False)
        output.setdefault("requires_timeseries", False)
        output.setdefault("suggested_output", "markdown")
        output.setdefault("tasks", [])
        self._apply_modality_overrides(output, query)
        return output

    @staticmethod
    def _apply_modality_overrides(output: Dict[str, Any], query: str) -> None:
        text = query.lower()
        if "excel" in text or ("export" in text and "pdf" not in text):
            output["query_type"] = "export_request"
            output["suggested_output"] = "excel"
        elif "pdf" in text and any(
            word in text for word in ("generate", "create", "report", "briefing", "review", "summary")
        ):
            output["query_type"] = "report_generation"
            output["suggested_output"] = "pdf"
