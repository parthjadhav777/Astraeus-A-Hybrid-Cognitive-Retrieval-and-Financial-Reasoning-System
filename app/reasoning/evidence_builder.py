from typing import List, Dict, Any


class EvidenceBuilder:
    def __init__(self):
        pass

    def build(self, retrieved_chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        evidence = []
        for chunk in retrieved_chunks:
            evidence.append({
                "source": chunk.get("source"),
                "content": chunk.get("content"),
                "metadata": {
                    "quarter": chunk.get("quarter"),
                    "section": chunk.get("section"),
                    "page": chunk.get("page"),
                },
            })
        return evidence
