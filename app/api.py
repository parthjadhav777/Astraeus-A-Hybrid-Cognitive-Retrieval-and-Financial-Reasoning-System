from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from app.config import DATA_DIR, EXPORTS_DIR, REPORTS_DIR
from app.ingestion.ingest_pipeline import IngestPipeline
from app.memory.memory_manager import MemoryManager
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.execution_planner import ExecutionPlanner
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.query_classifier import QueryClassifier
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.retrieval.hybrid_retriever import HybridRetriever

app = Flask(__name__)
CORS(app)

_planner = None


def get_planner():
    global _planner
    if _planner is None:
        print("Initializing planner...")
        ingest_pipeline = IngestPipeline(DATA_DIR)
        chunks = ingest_pipeline.load_and_chunk()
        print(f"Loaded {len(chunks)} content chunks")

        retriever = HybridRetriever()
        retriever.index_documents(chunks)

        classifier = QueryClassifier()
        llm_client = None
        try:
            from app.llm.classifier import GeminiQueryClassifier
            from app.llm.client import GeminiClient

            llm_client = GeminiClient()
            classifier = GeminiQueryClassifier(llm_client=llm_client)
            print("Gemini enabled for structured classification and analysis")
        except Exception as exc:
            print(f"Gemini unavailable, using local classifier/reasoner: {exc}")

        memory = MemoryManager()
        _planner = ExecutionPlanner(
            classifier=classifier,
            retriever=retriever,
            memory=memory,
            evidence_builder=EvidenceBuilder(),
            reasoner=FinancialReasoner(),
            synthesizer=ResponseSynthesizer(),
            llm_client=llm_client,
            data_dir=DATA_DIR,
        )
    return _planner


def _artifact_download_name(artifact_path: str) -> str:
    return Path(artifact_path).name


@app.route("/api/query", methods=["POST"])
def query():
    try:
        data = request.get_json() or {}
        query_text = (data.get("query") or "").strip()
        if not query_text:
            return jsonify({"error": "Query is required"}), 400

        planner = get_planner()
        result = planner.run_query(query_text)
        structured = result.get("structured") or {}
        artifact_path = result.get("artifact_path")

        payload = {
            "query": query_text,
            "response": result.get("response", ""),
            "answer": structured.get("answer"),
            "citations": structured.get("citations", []),
            "sources": structured.get("sources", []),
            "classification": result.get("classification", {}),
            "modality": result.get("modality"),
            "artifact_path": artifact_path,
            "artifact_download": (
                f"/api/download/{_artifact_download_name(artifact_path)}"
                if artifact_path
                else None
            ),
        }
        return jsonify(payload)
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/download/<path:filename>", methods=["GET"])
def download(filename):
    try:
        if filename.endswith(".pdf"):
            return send_from_directory(REPORTS_DIR, filename, as_attachment=True)
        if filename.endswith(".xlsx"):
            return send_from_directory(EXPORTS_DIR, filename, as_attachment=True)
        return jsonify({"error": "Invalid file type"}), 400
    except Exception as exc:
        return jsonify({"error": str(exc)}), 404


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "planner_initialized": _planner is not None})


if __name__ == "__main__":
    print("Starting Financial Analyst Chatbot API...")
    print(f"Data folder: {DATA_DIR}")
    print(f"Reports folder: {REPORTS_DIR}")
    print(f"Exports folder: {EXPORTS_DIR}")
    get_planner()
    app.run(host="0.0.0.0", port=5000, debug=False)
