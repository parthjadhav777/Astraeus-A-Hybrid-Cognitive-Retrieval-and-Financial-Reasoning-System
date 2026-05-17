from typing import Any, Dict, List, Set


def format_citation(evidence_item: Dict[str, Any]) -> str:
    source = evidence_item.get("source") or "unknown"
    metadata = evidence_item.get("metadata") or {}
    quarter = metadata.get("quarter") or evidence_item.get("quarter")
    section = metadata.get("section") or evidence_item.get("section")
    page = metadata.get("page") or evidence_item.get("page")

    parts = [source]
    if quarter:
        parts.append(str(quarter))
    if section and str(section).lower() not in {"unknown", "none", ""}:
        parts.append(str(section)[:60])
    if page is not None:
        parts.append(f"p.{page}")
    return " | ".join(parts)


def unique_sources(evidence: List[Dict[str, Any]]) -> List[str]:
    seen: Set[str] = set()
    ordered: List[str] = []
    for item in evidence:
        source = item.get("source")
        if source and source not in seen:
            seen.add(source)
            ordered.append(source)
    return ordered


def _clean_excerpt(content: str, max_len: int = 140) -> str:
    text = " ".join((content or "").split())
    if len(text) <= max_len:
        return text
    return text[: max_len - 3].rstrip() + "..."


def build_citations_block(evidence: List[Dict[str, Any]], limit: int = 10) -> str:
    if not evidence:
        return "## Sources & Citations\n\n_No supporting documents were retrieved for this answer._"

    lines = [
        "## Sources & Citations",
        "",
        "Facts in the answer above are grounded in the following documents:",
        "",
    ]
    seen_refs: Set[str] = set()
    index = 0
    for item in evidence:
        ref = format_citation(item)
        if ref in seen_refs:
            continue
        seen_refs.add(ref)
        index += 1
        excerpt = _clean_excerpt(item.get("content", ""))
        lines.append(f"{index}. **{ref}**")
        if excerpt:
            lines.append(f"   - _Excerpt:_ {excerpt}")
        lines.append("")
        if index >= limit:
            break

    doc_list = unique_sources(evidence)
    if doc_list:
        lines.append("**Documents referenced:** " + ", ".join(f"`{d}`" for d in doc_list))
    return "\n".join(lines).strip()
