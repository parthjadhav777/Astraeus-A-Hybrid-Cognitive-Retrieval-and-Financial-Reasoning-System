from typing import Dict, Any


class ResponseSynthesizer:
    def __init__(self):
        pass

    def synthesize(self, reasoning_output: Dict[str, Any]) -> str:
        analysis = reasoning_output.get("analysis", "No analysis available.")
        recommendation = reasoning_output.get("recommendation", "No recommendation generated.")
        return (
            "# Analyst-Oriented Financial Summary\n\n"
            "## Structured Reasoning\n\n"
            f"{analysis}\n\n"
            "## Recommendation\n\n"
            f"{recommendation}\n"
        )
