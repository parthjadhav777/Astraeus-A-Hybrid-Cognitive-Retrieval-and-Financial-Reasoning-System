"""Cross-verify pipeline with diverse queries and structural validation."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.acceptance_test import build_planner_local_only, extract_cited_sources

QUERIES = [
    {
        "id": "factual_q3_revenue",
        "query": "What was Q3 revenue?",
        "expect_modality": "markdown",
        "expect_sources_any": [".pdf", ".xls"],
        "min_sources": 1,
    },
    {
        "id": "cross_doc_stock",
        "query": "Did Q3 revenue performance align with Infosys stock price movement in FY26?",
        "expect_modality": "markdown",
        "must_include": ["500209.csv"],
        "min_sources": 2,
    },
    {
        "id": "comparative_margins",
        "query": "Compare Q2 and Q4 operating margins",
        "expect_modality": "markdown",
        "min_sources": 1,
    },
    {
        "id": "pdf_report",
        "query": "Generate an executive summary report of FY26 quarterly performance",
        "expect_modality": "pdf",
        "require_artifact": True,
    },
    {
        "id": "excel_export",
        "query": "Export quarterly revenue trends to Excel",
        "expect_modality": "excel",
        "require_artifact": True,
    },
    {
        "id": "uncertainty",
        "query": "What was Infosys revenue from Mars operations in Q3?",
        "expect_modality": "markdown",
        "allow_uncertainty_phrase": True,
    },
]

FOLLOW_UP = [
    ("Compare Q2 and Q4 operating margins", "Why did it decline?"),
]


def validate_row(planner, spec: dict) -> dict:
    result = planner.run_query(spec["query"])
    cited = extract_cited_sources(result)
    response = result.get("response") or ""
    modality = result.get("modality")
    artifact = result.get("artifact_path")

    checks = {
        "has_citations": "## Citations" in response,
        "modality_ok": modality == spec.get("expect_modality", modality),
        "min_sources": len(cited) >= spec.get("min_sources", 1),
        "must_include": all(m in cited or m in response for m in spec.get("must_include", [])),
        "artifact_ok": (
            Path(artifact).exists()
            if spec.get("require_artifact")
            else True
        ),
        "uncertainty_ok": (
            any(
                p in response.lower()
                for p in (
                    "do not",
                    "not explicitly",
                    "no relevant",
                    "insufficient",
                    "uncertain",
                    "cannot",
                    "not found",
                    "not available",
                )
            )
            if spec.get("allow_uncertainty_phrase")
            else True
        ),
    }
    return {
        "id": spec["id"],
        "query": spec["query"],
        "pass": all(checks.values()),
        "modality": modality,
        "cited_sources": sorted(cited),
        "artifact_path": artifact,
        "checks": checks,
        "response_excerpt": response[:400],
    }


def main():
    print("Building planner (local mode, ~3-5 min first load)...")
    planner, chunks = build_planner_local_only()
    print(f"Indexed {len(chunks)} chunks\n")

    results = []
    for spec in QUERIES:
        print(f"Testing: {spec['id']}...")
        row = validate_row(planner, spec)
        results.append(row)
        status = "PASS" if row["pass"] else "FAIL"
        print(f"  [{status}] sources={row['cited_sources']} modality={row['modality']}\n")

    print("Testing follow-up chain...")
    from app.memory.memory_manager import MemoryManager

    planner.memory = MemoryManager()
    first = planner.run_query(FOLLOW_UP[0][0])
    second = planner.run_query(FOLLOW_UP[0][1])
    follow_ok = (
        second.get("resolution", {}).get("is_follow_up")
        and "operating margin" in (second.get("resolved_query") or "").lower()
        and "## Citations" in (second.get("response") or "")
    )
    results.append({
        "id": "follow_up_chain",
        "query": f"{FOLLOW_UP[0][0]} -> {FOLLOW_UP[0][1]}",
        "pass": follow_ok,
        "resolved_query": second.get("resolved_query"),
        "cited_sources": sorted(extract_cited_sources(second)),
        "checks": {"follow_up": follow_ok},
    })
    print(f"  [{'PASS' if follow_ok else 'FAIL'}] resolved={second.get('resolved_query')}\n")

    passed = sum(1 for r in results if r["pass"])
    out = ROOT / "tests" / "validation_report.json"
    out.write_text(
        json.dumps({"passed": passed, "total": len(results), "results": results}, indent=2),
        encoding="utf-8",
    )
    print("=" * 50)
    print(f"VALIDATION: {passed}/{len(results)} passed")
    print(f"Report: {out}")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
