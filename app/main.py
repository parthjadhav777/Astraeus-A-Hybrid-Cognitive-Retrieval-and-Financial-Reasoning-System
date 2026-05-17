import sys

from app.config import DATA_DIR, EXPORTS_DIR, REPORTS_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.memory.memory_manager import MemoryManager
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.execution_planner import ExecutionPlanner
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.query_classifier import QueryClassifier
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.retrieval.hybrid_retriever import HybridRetriever


def build_planner() -> ExecutionPlanner:
    print("Hybrid Financial Cognitive Retrieval System")
    print("Data folder:", DATA_DIR)
    print("Reports folder:", REPORTS_DIR)
    print("Exports folder:", EXPORTS_DIR)

    print("\nLoading documents and building retrieval index...")
    ingest_pipeline = IngestPipeline(DATA_DIR)
    chunks = ingest_pipeline.load_and_chunk()
    print(f"  - Loaded {len(chunks)} content chunks")

    retriever = HybridRetriever()
    retriever.index_documents(chunks)

    classifier = QueryClassifier()
    llm_client = None
    try:
        from app.llm.classifier import GeminiQueryClassifier
        from app.llm.client import GeminiClient

        llm_client = GeminiClient()
        classifier = GeminiQueryClassifier(llm_client=llm_client)
        print("  - Gemini enabled for structured classification and analysis")
    except Exception as exc:
        print(f"  - Gemini unavailable, using local classifier/reasoner: {exc}")

    memory = MemoryManager()
    return ExecutionPlanner(
        classifier=classifier,
        retriever=retriever,
        memory=memory,
        evidence_builder=EvidenceBuilder(),
        reasoner=FinancialReasoner(),
        synthesizer=ResponseSynthesizer(),
        llm_client=llm_client,
        data_dir=DATA_DIR,
    )


def run_interactive(planner: ExecutionPlanner):
    print("\nInteractive mode ready. Type a financial question, or 'exit' to quit.\n")
    while True:
        try:
            query = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break
        if not query:
            continue
        if query.lower() in {"exit", "quit"}:
            break

        result = planner.run_query(query)
        structured = result.get("structured") or {}
        print("\n" + (result.get("response") or ""))
        if structured.get("sources"):
            print("\n---\n_Sources:_", ", ".join(structured["sources"]))
        if result.get("artifact_path"):
            print(f"\n_Download:_ `{result['artifact_path']}`")
        print()


def main():
    planner = build_planner()

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        result = planner.run_query(query)
        print("\n" + (result.get("response") or ""))
        return

    sample_query = "What was Q3 revenue?"
    print(f"\nRunning sample query: {sample_query}")
    result = planner.run_query(sample_query)
    print("\n" + (result.get("response") or ""))

    run_interactive(planner)


if __name__ == "__main__":
    main()
