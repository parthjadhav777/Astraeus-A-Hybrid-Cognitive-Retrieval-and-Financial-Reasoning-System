"""Run a single query through the full pipeline (non-interactive)."""
import sys

from app.main import build_planner


def main():
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "What was Q3 revenue?"
    planner = build_planner()
    result = planner.run_query(query)
    print("\n=== Response ===\n")
    print(result["response"])
    print("\n=== Classification ===")
    print(result["classification"])
    if result.get("artifact_path"):
        print("\n=== Artifact ===")
        print(result["artifact_path"])


if __name__ == "__main__":
    main()
