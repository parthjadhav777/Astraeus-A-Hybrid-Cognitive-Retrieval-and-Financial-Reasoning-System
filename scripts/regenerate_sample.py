"""Regenerate a single sample conversation by id. Usage: python scripts/regenerate_sample.py 02_pdf_margin_trend_review"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.generate_sample_conversations import (
    EXCEL_CONVERSATIONS,
    PDF_CONVERSATIONS,
    build_gemini_planner,
    run_with_retry,
    save_conversation,
    write_index,
)
import json

ALL = {c["id"]: (c, "pdf") for c in PDF_CONVERSATIONS}
ALL.update({c["id"]: (c, "excel") for c in EXCEL_CONVERSATIONS})


def main():
    sample_id = sys.argv[1] if len(sys.argv) > 1 else "02_pdf_margin_trend_review"
    if sample_id not in ALL:
        raise SystemExit(f"Unknown id. Choose from: {', '.join(ALL)}")
    spec, expected = ALL[sample_id]
    planner = build_gemini_planner()
    result = run_with_retry(planner, spec["query"])
    row = save_conversation(spec, result, expected)
    manifest_path = ROOT / "samples" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    manifest = [r for r in manifest if r.get("id") != sample_id] + [row]
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_index(manifest)
    print(f"Regenerated {sample_id}: pass={row['pass']} artifact={row.get('artifact')}")


if __name__ == "__main__":
    main()
