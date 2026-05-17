"""
Assignment requirement acceptance tests.
Run: PYTHONPATH=. python scripts/acceptance_test.py
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import DATA_DIR, EXPORTS_DIR, REPORTS_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.main import build_planner
from app.memory.memory_manager import MemoryManager
from app.reasoning.query_classifier import QueryClassifier

EXPECTED_DOCS = {
    "500209.csv",
    "ifrs-usd-press-release_q1.pdf",
    "ifrs-usd-press-release_q2.pdf",
    "ifrs-usd-press-release_q3.pdf",
    "ifrs-usd-press-release_q4.pdf",
    "infosys-ar-25.pdf",
    "investor-sheet.xls",
}


def check_ingestion() -> dict:
    files = {p.name for p in DATA_DIR.iterdir() if p.is_file()}
    missing = EXPECTED_DOCS - files
    pipeline = IngestPipeline(DATA_DIR)
    chunks = pipeline.load_and_chunk()
    sources = {c.get("source") for c in chunks if c.get("source")}
    covered = {s for s in sources if s in EXPECTED_DOCS}
    return {
        "name": "All 7 documents present and ingested",
        "pass": not missing and len(covered) == 7,
        "details": {
            "files_on_disk": sorted(files),
            "missing_files": sorted(missing),
            "chunk_count": len(chunks),
            "sources_in_index": sorted(covered),
        },
    }


def extract_cited_sources(result: dict) -> set[str]:
    sources = set()
    for item in result.get("evidence") or []:
        if item.get("source"):
            sources.add(item["source"])
    text = result.get("response") or ""
    for doc in EXPECTED_DOCS:
        if doc in text:
            sources.add(doc)
    return sources


def run_scenario(planner, name: str, query: str, checks: dict) -> dict:
    result = planner.run_query(query)
    cited = extract_cited_sources(result)
    modality = result.get("modality")
    artifact = result.get("artifact_path")
    resolution = result.get("resolution") or {}

    outcomes = {
        "has_citations_section": "## Citations" in (result.get("response") or ""),
        "cited_at_least_one_doc": len(cited) >= 1,
        "cited_min_sources": len(cited) >= checks.get("min_sources", 1),
        "cross_doc_types": _cross_doc_types(cited) if checks.get("require_cross_doc") else True,
        "includes_csv": "500209.csv" in cited if checks.get("require_csv") else True,
        "modality_is": modality == checks.get("expected_modality") if checks.get("expected_modality") else True,
        "artifact_exists": Path(artifact).exists() if checks.get("require_artifact") else True,
        "artifact_ext": (
            str(artifact).lower().endswith(checks["artifact_ext"])
            if checks.get("artifact_ext") and artifact
            else True
        ),
        "follow_up_resolved": (
            bool(resolution.get("replacements") or resolution.get("is_follow_up"))
            if checks.get("is_follow_up")
            else True
        ),
    }
    passed = all(outcomes.values())
    return {
        "name": name,
        "query": query,
        "pass": passed,
        "modality": modality,
        "artifact_path": artifact,
        "cited_sources": sorted(cited),
        "classification": result.get("classification"),
        "resolution": resolution if checks.get("is_follow_up") else None,
        "checks": outcomes,
        "response_preview": (result.get("response") or "")[:500],
    }


def _cross_doc_types(sources: set[str]) -> bool:
    types = set()
    for s in sources:
        if s.endswith(".pdf"):
            types.add("pdf")
        elif s.endswith(".csv"):
            types.add("csv")
        elif s.endswith((".xls", ".xlsx")):
            types.add("excel")
    return len(types) >= 2


def build_planner_local_only():
    """Build planner without Gemini (avoids API rate limits during batch tests)."""
    import os

    os.environ.pop("GOOGLE_API_KEY", None)
    from app.config import DATA_DIR
    from app.ingestion.ingest_pipeline import IngestPipeline
    from app.reasoning.evidence_builder import EvidenceBuilder
    from app.reasoning.execution_planner import ExecutionPlanner
    from app.reasoning.financial_reasoner import FinancialReasoner
    from app.reasoning.response_synthesizer import ResponseSynthesizer
    from app.retrieval.hybrid_retriever import HybridRetriever

    ingest = IngestPipeline(DATA_DIR)
    chunks = ingest.load_and_chunk()
    retriever = HybridRetriever()
    retriever.index_documents(chunks)
    return ExecutionPlanner(
        classifier=QueryClassifier(),
        retriever=retriever,
        memory=MemoryManager(),
        evidence_builder=EvidenceBuilder(),
        reasoner=FinancialReasoner(),
        synthesizer=ResponseSynthesizer(),
        llm_client=None,
        data_dir=DATA_DIR,
    ), chunks


def main():
    use_gemini = "--gemini" in sys.argv
    print("=" * 60)
    print("ASSIGNMENT ACCEPTANCE TEST")
    print(f"Mode: {'Gemini + local retrieval' if use_gemini else 'Local classifier (pipeline only)'}")
    print("=" * 60)

    results = [check_ingestion()]
    print(f"\n[{'PASS' if results[0]['pass'] else 'FAIL'}] {results[0]['name']}")
    print(json.dumps(results[0]["details"], indent=2))

    print("\nBuilding planner (loads embeddings — may take a few minutes)...")
    if use_gemini:
        planner = build_planner()
    else:
        planner, _ = build_planner_local_only()
        print("  - Using local classifier/reasoner (add --gemini to test LLM path)")

    scenarios = [
        (
            "Citations on factual lookup",
            "What was Q3 revenue?",
            {"min_sources": 1, "expected_modality": "markdown"},
        ),
        (
            "Cross-document retrieval (PDF + CSV)",
            "Did Q3 revenue performance align with Infosys stock price movement in FY26?",
            {
                "min_sources": 2,
                "require_cross_doc": True,
                "require_csv": True,
                "expected_modality": "markdown",
            },
        ),
        (
            "PDF output (report)",
            "Generate a quarterly performance summary report for FY26",
            {
                "expected_modality": "pdf",
                "require_artifact": True,
                "artifact_ext": ".pdf",
                "min_sources": 1,
            },
        ),
        (
            "Excel output (export)",
            "Export employee headcount trends to Excel",
            {
                "expected_modality": "excel",
                "require_artifact": True,
                "artifact_ext": ".xlsx",
                "min_sources": 1,
            },
        ),
    ]

    for name, query, checks in scenarios:
        print(f"\nRunning: {name}")
        print(f"  Query: {query}")
        row = run_scenario(planner, name, query, checks)
        results.append(row)
        status = "PASS" if row["pass"] else "FAIL"
        print(f"  [{status}] modality={row['modality']} sources={row['cited_sources']}")
        if row.get("artifact_path"):
            print(f"  artifact: {row['artifact_path']}")

    print("\nRunning follow-up conversation test...")
    planner.memory = MemoryManager()
    first = planner.run_query("Compare Q2 and Q4 operating margins")
    second = run_scenario(
        planner,
        "Follow-up question uses memory",
        "Why did it decline?",
        {"is_follow_up": True, "min_sources": 1, "expected_modality": "markdown"},
    )
    second["prior_query"] = "Compare Q2 and Q4 operating margins"
    second["prior_cited"] = sorted(extract_cited_sources(first))
    results.append(second)
    print(f"  [{'PASS' if second['pass'] else 'FAIL'}] resolution={second.get('resolution')}")

    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    report_path = ROOT / "tests" / "acceptance_report.json"
    report_path.parent.mkdir(exist_ok=True)
    summary = {
        "timestamp": datetime.now().isoformat(),
        "passed": passed,
        "total": total,
        "all_passed": passed == total,
        "results": results,
    }
    report_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("\n" + "=" * 60)
    print(f"SUMMARY: {passed}/{total} passed")
    print(f"Report: {report_path}")
    print("=" * 60)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
