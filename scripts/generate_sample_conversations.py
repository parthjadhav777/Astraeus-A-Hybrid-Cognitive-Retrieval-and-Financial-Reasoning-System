"""
Generate 6 Gemini-only sample conversations (3 PDF + 3 Excel) for submission.
Requires GOOGLE_API_KEY in .env or environment.

Run:
  PYTHONPATH=. python scripts/generate_sample_conversations.py
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from app.config import DATA_DIR, EXPORTS_DIR, REPORTS_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.llm.classifier import GeminiQueryClassifier
from app.llm.client import GeminiClient
from app.memory.memory_manager import MemoryManager
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.execution_planner import ExecutionPlanner
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.retrieval.hybrid_retriever import HybridRetriever

SAMPLES_DIR = ROOT / "samples"
ARTIFACTS_DIR = SAMPLES_DIR / "artifacts"
DELAY_SECONDS = 45
MAX_RETRIES = 4

PDF_CONVERSATIONS = [
    {
        "id": "01_pdf_fy26_executive_summary",
        "title": "FY26 Executive Summary (PDF)",
        "query": (
            "Generate an executive summary PDF report of Infosys FY26 quarterly "
            "performance using all four quarterly press releases and the annual report."
        ),
    },
    {
        "id": "02_pdf_margin_trend_review",
        "title": "Q1–Q4 Margin Trend Review (PDF)",
        "query": (
            "Create a PDF quarterly review analyzing operating margin trends from "
            "Q1 through Q4 FY26 with management commentary and citations."
        ),
    },
    {
        "id": "03_pdf_investment_briefing",
        "title": "FY26 Investment Briefing (PDF)",
        "query": (
            "Generate a PDF investment briefing on FY26 covering revenue growth, "
            "large deal wins, margin movement, and forward guidance."
        ),
    },
]

EXCEL_CONVERSATIONS = [
    {
        "id": "04_excel_employee_trends",
        "title": "Employee Headcount Trends (Excel)",
        "query": "Export multi-year employee headcount and utilization trends from the investor sheet to Excel.",
    },
    {
        "id": "05_excel_revenue_pl_metrics",
        "title": "Quarterly P&L Metrics (Excel)",
        "query": (
            "Export quarterly consolidated revenue, operating margin, and net profit "
            "metrics from the investor workbook to Excel with supporting evidence."
        ),
    },
    {
        "id": "06_excel_margin_comparison",
        "title": "Q2 vs Q4 Margin Comparison (Excel)",
        "query": (
            "Export a Q2 versus Q4 FY26 operating margin comparison with "
            "calculations and source references to Excel."
        ),
    },
]


def build_gemini_planner() -> ExecutionPlanner:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is required. Set it in .env before running.")

    print("Building Gemini-only planner...")
    chunks = IngestPipeline(DATA_DIR).load_and_chunk()
    print(f"  Loaded {len(chunks)} chunks")

    retriever = HybridRetriever()
    retriever.index_documents(chunks)

    llm_client = GeminiClient(api_key=api_key)
    classifier = GeminiQueryClassifier(llm_client=llm_client)

    return ExecutionPlanner(
        classifier=classifier,
        retriever=retriever,
        memory=MemoryManager(),
        evidence_builder=EvidenceBuilder(),
        reasoner=FinancialReasoner(),
        synthesizer=ResponseSynthesizer(),
        llm_client=llm_client,
        data_dir=DATA_DIR,
    )


def run_with_retry(planner: ExecutionPlanner, query: str) -> dict:
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return planner.run_query(query)
        except Exception as exc:
            last_error = exc
            msg = str(exc).lower()
            if "429" in msg or "quota" in msg or "resource_exhausted" in msg:
                wait = DELAY_SECONDS * attempt
                print(f"  Rate limited, waiting {wait}s (attempt {attempt}/{MAX_RETRIES})...")
                time.sleep(wait)
            else:
                raise
    raise last_error


def save_conversation(spec: dict, result: dict, expected_modality: str) -> dict:
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    cited = sorted({
        item.get("source")
        for item in (result.get("evidence") or [])
        if item.get("source")
    })
    modality = result.get("modality")
    artifact_src = result.get("artifact_path")
    artifact_copy = None

    if artifact_src and Path(artifact_src).exists():
        dest = ARTIFACTS_DIR / f"{spec['id']}{Path(artifact_src).suffix}"
        shutil.copy2(artifact_src, dest)
        artifact_copy = str(dest.relative_to(ROOT))

    md_path = SAMPLES_DIR / f"{spec['id']}.md"
    body = f"""# Sample Conversation: {spec['title']}

**Mode:** Gemini API only (`gemini-2.5-flash`)  
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M")}  
**Expected output:** {expected_modality.upper()}  
**Actual modality:** {modality}

## User

{spec['query']}

## Assistant

{result.get('response', '')}

## Classification

```json
{json.dumps(result.get('classification', {}), indent=2)}
```

## Sources cited

{chr(10).join(f'- {s}' for s in cited) or '- (none)'}

## Artifact

{artifact_copy or '_No file artifact (check modality)_'}

## Validation

- Citations present: {'## Citations' in (result.get('response') or '')}
- Expected modality match: {modality == expected_modality}
- Artifact file exists: {bool(artifact_copy and Path(ROOT / artifact_copy).exists())}
"""
    md_path.write_text(body, encoding="utf-8")

    return {
        "id": spec["id"],
        "modality": modality,
        "expected_modality": expected_modality,
        "pass": modality == expected_modality and "Sources & Citations" in (result.get("response") or ""),
        "artifact": artifact_copy,
        "sources": cited,
        "markdown": str(md_path.relative_to(ROOT)),
    }


def write_index(summary: list) -> None:
    lines = [
        "# Sample Conversations (Gemini)",
        "",
        "Six submission-ready conversations generated with **Gemini only** "
        "(no local classifier/reasoner fallback).",
        "",
        "## PDF outputs",
        "",
    ]
    for row in summary[:3]:
        lines.append(f"- [{row['id']}]({row['markdown']}) — artifact: `{row.get('artifact') or 'n/a'}`")
    lines.extend(["", "## Excel outputs", ""])
    for row in summary[3:]:
        lines.append(f"- [{row['id']}]({row['markdown']}) — artifact: `{row.get('artifact') or 'n/a'}`")
    lines.extend([
        "",
        "## Regenerate",
        "",
        "```bash",
        "PYTHONPATH=. python scripts/generate_sample_conversations.py",
        "```",
        "",
    ])
    (SAMPLES_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    planner = build_gemini_planner()
    summary = []

    all_specs = [(c, "pdf") for c in PDF_CONVERSATIONS] + [(c, "excel") for c in EXCEL_CONVERSATIONS]
    for idx, (spec, expected) in enumerate(all_specs, start=1):
        print(f"\n[{idx}/6] {spec['title']}")
        print(f"  Q: {spec['query'][:80]}...")
        result = run_with_retry(planner, spec["query"])
        row = save_conversation(spec, result, expected)
        summary.append(row)
        status = "OK" if row["pass"] else "CHECK"
        print(f"  [{status}] modality={row['modality']} artifact={row.get('artifact')}")
        if idx < len(all_specs):
            print(f"  Waiting {DELAY_SECONDS}s for API rate limit...")
            time.sleep(DELAY_SECONDS)

    write_index(summary)
    manifest = SAMPLES_DIR / "manifest.json"
    manifest.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    passed = sum(1 for r in summary if r["pass"])
    print(f"\nDone: {passed}/6 conversations saved under samples/")
    print(f"Manifest: {manifest}")
    return 0 if passed == 6 else 1


if __name__ == "__main__":
    raise SystemExit(main())
