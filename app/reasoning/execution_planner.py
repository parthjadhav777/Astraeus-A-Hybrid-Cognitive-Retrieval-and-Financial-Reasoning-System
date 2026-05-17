from pathlib import Path
from typing import Any, Dict, List, Optional

from app.analytics.dataframe_engine import DataFrameEngine
from app.analytics.stock_analyzer import StockAnalyzer
from app.config import DATA_DIR
from app.memory.memory_manager import MemoryManager
from app.prompts.llm_prompts import ANALYSIS_PROMPT_TEMPLATE
from app.prompts.reasoning_prompts import FINANCIAL_REASONING_PROMPT
from app.reasoning.evidence_builder import EvidenceBuilder
from app.reasoning.financial_reasoner import FinancialReasoner
from app.reasoning.output_planner import OutputPlanner
from app.reasoning.response_synthesizer import ResponseSynthesizer
from app.retrieval.hybrid_retriever import HybridRetriever
from app.retrieval.retrieval_planner import RetrievalPlanner

try:
    from app.llm.client import GeminiClient
except ImportError:
    GeminiClient = None


class ExecutionPlanner:
    def __init__(
        self,
        classifier: Any,
        retriever: HybridRetriever,
        memory: MemoryManager,
        evidence_builder: Optional[EvidenceBuilder] = None,
        reasoner: Optional[FinancialReasoner] = None,
        synthesizer: Optional[ResponseSynthesizer] = None,
        llm_client: Optional[GeminiClient] = None,
        data_dir: Path = None,
    ):
        self.classifier = classifier
        self.retriever = retriever
        self.memory = memory
        self.evidence_builder = evidence_builder or EvidenceBuilder()
        self.reasoner = reasoner or FinancialReasoner()
        self.synthesizer = synthesizer or ResponseSynthesizer()
        self.llm_client = llm_client
        self.retrieval_planner = RetrievalPlanner()
        self.output_planner = OutputPlanner()
        self.dataframe_engine = DataFrameEngine(data_dir or DATA_DIR)
        self.stock_analyzer = StockAnalyzer()

    def run_query(self, query: str) -> Dict[str, Any]:
        resolution = self.memory.resolve_query(query)
        effective_query = resolution.get("resolved_query", query)

        classification = self.classifier.classify(effective_query)
        if resolution.get("is_follow_up") and classification.get("query_type") == "factual_lookup":
            classification["query_type"] = "followup_query"

        retrieval_plan = self.retrieval_planner.plan(effective_query, classification)
        retrieved = self.retriever.retrieve(
            retrieval_plan["query"],
            top_k=retrieval_plan["top_k"],
            metadata_filters=retrieval_plan["metadata_filters"],
        )

        evidence = self.evidence_builder.build(retrieved)
        evidence_packets = self.evidence_builder.compress(evidence)
        analytics = self._run_analytics(classification, effective_query)

        reasoning = self._reason(effective_query, classification, evidence, evidence_packets, analytics)
        modality = classification.get("suggested_output", "markdown")

        draft = self.synthesizer.synthesize(
            reasoning,
            query=effective_query,
            modality=modality,
        )
        output = self.output_planner.produce(
            query=effective_query,
            classification=classification,
            response_text=draft,
            evidence=evidence,
            analytics=analytics,
        )
        formatted = self.synthesizer.synthesize(
            reasoning,
            query=effective_query,
            artifact_path=output.get("artifact_path"),
            modality=output.get("modality", modality),
        )
        output["response"] = formatted
        fmt = reasoning.get("formatted") or {}
        output["structured"] = {
            "answer": fmt.get("answer"),
            "citations": fmt.get("citations"),
            "sources": fmt.get("sources"),
        }

        self._update_memory(query, effective_query, classification, output)
        return {
            "query": query,
            "resolved_query": effective_query,
            "resolution": resolution,
            "classification": classification,
            "retrieval_plan": retrieval_plan,
            "retrieved": retrieved,
            "evidence": evidence,
            "evidence_packets": evidence_packets,
            "analytics": analytics,
            "reasoning": reasoning,
            "response": output["response"],
            "artifact_path": output.get("artifact_path"),
            "modality": output.get("modality"),
        }

    def _run_analytics(self, classification: Dict[str, Any], query: str) -> Optional[Dict[str, Any]]:
        query_type = classification.get("query_type")
        if not classification.get("requires_calculation") and not classification.get("requires_timeseries"):
            if query_type not in {"trend_analysis", "metric_computation", "comparative_analysis"}:
                return None

        analytics: Dict[str, Any] = {}
        try:
            stock_summary = self.dataframe_engine.stock_summary()
            analytics.update(stock_summary)
        except Exception as exc:
            analytics["error"] = str(exc)
            return analytics

        if classification.get("requires_timeseries") or query_type == "trend_analysis":
            rows = analytics.get("rows") or []
            event_date = self._extract_event_date(query)
            reaction = self.stock_analyzer.analyze_price_reaction(rows, event_date=event_date)
            analytics.update(reaction)

        return analytics

    def _reason(
        self,
        query: str,
        classification: Dict[str, Any],
        evidence: List[Dict[str, Any]],
        evidence_packets: List[Dict[str, Any]],
        analytics: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        if self.llm_client:
            prompt = (
                f"{FINANCIAL_REASONING_PROMPT}\n\n"
                f"{ANALYSIS_PROMPT_TEMPLATE.format(query=query, classification=classification, evidence=self.evidence_builder.format_for_prompt(evidence, evidence_packets))}\n\n"
                f"Computed analytics: {analytics or 'None'}"
            )
            analysis = self.llm_client.generate(prompt, max_output_tokens=900, temperature=0.2)
            return {
                "evidence": evidence,
                "evidence_packets": evidence_packets,
                "analytics": analytics,
                "analysis": analysis,
                "recommendation": "Validate figures against source filings and exported artifacts.",
                "system_prompt": FINANCIAL_REASONING_PROMPT,
            }

        return self.reasoner.reason(classification, evidence, evidence_packets, analytics)

    def _update_memory(self, query: str, effective_query: str, classification: Dict[str, Any], output: Dict[str, Any]):
        quarters = classification.get("quarters") or []
        entities = classification.get("entities") or []
        self.memory.update_short_term({
            "active_metrics": entities,
            "active_period": quarters[0] if quarters else self.memory.short_term.state.get("active_period"),
            "conversation_goal": classification.get("query_type"),
            "previous_comparison": self._comparison_label(quarters),
            "last_generated_output": output.get("modality"),
        })
        self.memory.update_analytical({
            "conversation_goal": classification.get("query_type"),
            "active_metrics": entities,
        })
        for entity in entities:
            self.memory.add_entity(entity)
        self.memory.add_output({
            "query": query,
            "resolved_query": effective_query,
            "response": output.get("response"),
            "modality": output.get("modality"),
            "artifact_path": output.get("artifact_path"),
        })

    @staticmethod
    def _comparison_label(quarters: List[str]) -> Optional[str]:
        if len(quarters) >= 2:
            return f"{quarters[0]} vs {quarters[1]}"
        return None

    @staticmethod
    def _extract_event_date(query: str) -> Optional[str]:
        import re

        match = re.search(r"\b(\d{1,2}[-/ ]\w+[-/ ]\d{2,4})\b", query)
        return match.group(1) if match else None
