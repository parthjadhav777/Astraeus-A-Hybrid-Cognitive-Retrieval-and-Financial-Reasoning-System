from app.config import DATA_DIR, REPORTS_DIR, EXPORTS_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.retrieval.hybrid_retriever import HybridRetriever
from app.reasoning.query_classifier import QueryClassifier
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.reasoning.execution_planner import ExecutionPlanner
from app.memory.memory_manager import MemoryManager


def main():
    print("Hybrid Financial Cognitive Retrieval System")
    print("Data folder:", DATA_DIR)
    print("Reports folder:", REPORTS_DIR)
    print("Exports folder:", EXPORTS_DIR)

    print("\n1. Loading documents and building retrieval index")
    ingest_pipeline = IngestPipeline(DATA_DIR)
    chunks = ingest_pipeline.load_and_chunk()
    print(f"  - Loaded {len(chunks)} content chunks from data sources")

    retriever = HybridRetriever()
    retriever.index_documents(chunks)

    classifier = QueryClassifier()
    memory = MemoryManager()
    planner = ExecutionPlanner(
        classifier=classifier,
        retriever=retriever,
        memory=memory,
        evidence_builder=EvidenceBuilder(),
        reasoner=FinancialReasoner(),
        synthesizer=ResponseSynthesizer(),
    )

    sample_query = "What was Q3 revenue?"
    print(f"\n2. Running sample query: {sample_query}")
    result = planner.run_query(sample_query)
    print("\n=== Response ===")
    print(result["response"])
    print("\n=== Classification ===")
    print(result["classification"])
    print("\n=== Retrieved Chunks ===")
    for idx, chunk in enumerate(result["retrieved"], start=1):
        print(f"{idx}. [{chunk.get('source')}] {chunk.get('content')[:140]}...")


if __name__ == "__main__":
    main()
