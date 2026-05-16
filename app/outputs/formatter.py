from typing import Dict, Any


class OutputFormatter:
    def __init__(self):
        pass

    def to_markdown(self, payload: Dict[str, Any]) -> str:
        title = payload.get("title", "Financial Analysis")
        sections = payload.get("sections", [])
        md = [f"# {title}"]
        for section in sections:
            md.append(f"## {section.get('title')}")
            md.append(section.get('body', ""))
        return "\n\n".join(md)

    def to_json(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return payload
