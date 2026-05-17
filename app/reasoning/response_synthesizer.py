from typing import Any, Dict, Optional

from app.utils.response_formatter import format_chat_response


class ResponseSynthesizer:
    def synthesize(
        self,
        reasoning_output: Dict[str, Any],
        query: str = "",
        artifact_path: Optional[str] = None,
        modality: str = "markdown",
        include_citations: bool = True,
    ) -> str:
        evidence = reasoning_output.get("evidence") or []
        formatted = format_chat_response(
            query=query or "Your question",
            analysis=reasoning_output.get("analysis", ""),
            evidence=evidence if include_citations else [],
            recommendation=reasoning_output.get("recommendation"),
            artifact_path=artifact_path,
            modality=modality,
            analytics=reasoning_output.get("analytics"),
        )
        reasoning_output["formatted"] = formatted
        return formatted["formatted_response"]
