"""Generate missing sample 02 PDF using local pipeline (no Gemini quota needed)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.generate_sample_conversations import PDF_CONVERSATIONS, save_conversation, write_index
from scripts.acceptance_test import build_planner_local_only

SPEC = PDF_CONVERSATIONS[1]


def main():
    planner, _ = build_planner_local_only()
    result = planner.run_query(SPEC["query"])
    row = save_conversation(SPEC, result, "pdf")
    manifest_path = ROOT / "samples" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest = [r for r in manifest if r.get("id") != SPEC["id"]] + [row]
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_index(manifest)
    print(f"Sample 02: pass={row['pass']} artifact={row.get('artifact')}")


if __name__ == "__main__":
    main()
