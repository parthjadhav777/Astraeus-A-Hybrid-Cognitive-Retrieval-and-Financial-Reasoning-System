from typing import Dict, Any, List
from app.reasoning.query_classifier import QueryClassifier
from app.retrieval.hybrid_retriever import HybridRetriever
from app.memory.memory_manager import MemoryManager
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.response_synthesizer import ResponseSynthesizer


class ExecutionPlanner:
    def __init__(
        self,
        classifier: QueryClassifier,
        retriever: HybridRetriever,
        memory: MemoryManager,
        evidence_builder: EvidenceBuilder,
        reasoner: FinancialReasoner,
        synthesizer: ResponseSynthesizer,
    ):
        self.classifier = classifier
        self.retriever = retriever
        self.memory = memory
        self.evidence_builder = evidence_builder
        self.reasoner = reasoner
        self.synthesizer = synthesizer

    def run_query(self, query: str) -> Dict[str, Any]:
        classification = self.classifier.classify(query)
        retrieved = self.retriever.retrieve(query, top_k=8)
        evidence = self.evidence_builder.build(retrieved)
        reasoning = self.reasoner.reason(classification, evidence)
        response = self.synthesizer.synthesize(reasoning)

        self.memory.update_short_term({
            "active_metrics": classification.get("entities", []),
            "active_period": classification.get("quarters", [None])[0],
            "conversation_goal": classification.get("query_type"),
        })
        self.memory.add_output({"query": query, "response": response})

        return {
            "query": query,
            "classification": classification,
            "retrieved": retrieved,
            "evidence": evidence,
            "reasoning": reasoning,
            "response": response,
        }
