# Reflection

## 1. What makes this chatbot feel intelligent rather than keyword search?

Several design choices go beyond “retrieve chunks → paste into an LLM”:

**Query-aware routing.** Each question is classified into a financial taxonomy (factual lookup, comparison, trend analysis, report generation, export, follow-up, etc.). That drives which tools run: hybrid retrieval only, analytics on the stock CSV, PDF generation, or Excel export. A keyword search treats every question the same; this system does not.

**Hybrid retrieval.** BM25 handles exact tokens (quarter labels, metrics, tickers); dense embeddings handle semantic commentary. Results are fused and reranked with a cross-encoder. Metadata filters and a dedicated stock-CSV path improve cross-document questions (e.g. revenue vs `500209.csv`).

**Evidence compression.** Retrieved chunks are grouped into metric-level “packets” before reasoning, so the model sees trends and sources—not a wall of raw text.

**Structured memory.** Follow-ups like “Why did it decline?” resolve `it` to the last metric and period instead of replaying the full chat log.

**Analyst-style answers.** Gemini is prompted for a direct answer, supporting analysis, and explicit uncertainty. A formatter adds a consistent layout and a separate citations block so every claim is tied to filenames.

**Automatic output modality.** The system picks Markdown, PDF, or Excel from the question—users do not choose the format.

Together, this mimics how an analyst works: classify the ask, pull the right sources, compute when needed, synthesize with citations, and deliver the right artifact.

## 2. Where does it still fall short?

A real analyst would likely notice:

**Numeric precision.** Figures in PDFs are not parsed with layout-aware table extraction. Revenue or margin “answers” often point to the right document but may not state an exact number unless it appears clearly in a retrieved snippet. The Excel/CSV path is stronger for numbers than unstructured PDF text.

**Hallucination risk under pressure.** Prompts require evidence-only answers, but Gemini can still over-interpret weak snippets. The local fallback is more conservative but less articulate.

**Quarter alignment on stock data.** Stock CSV rows use trading dates, not fiscal quarter labels. Event-window analysis is heuristic, not calendar-aligned to earnings dates.

**PDF quality.** Reports are ReportLab text summaries, not polished investor-deck layouts with charts.

**API limits.** Free-tier Gemini quotas can interrupt long demo sessions; retries and delays are required.

**Sample 02 edge case.** One PDF sample initially classified as Markdown when the model emphasized “analyzing” over “generate PDF”; fixed with explicit PDF/export overrides in the classifier.

## 3. Which AI tools were used, and what was fixed manually?

| Tool | Role |
|------|------|
| **Google Gemini** (`gemini-2.5-flash`) | Query classification (JSON) and financial analysis |
| **Cursor / AI coding assistants** | Architecture, implementation, tests, documentation |
| **sentence-transformers** | Embeddings (`all-MiniLM-L6-v2`) and cross-encoder reranking |
| **scikit-learn / FAISS** | BM25-style sparse search and vector index |

**Implemented or corrected without relying on the LLM:**

- Full ingestion and chunking pipeline for PDF, Excel, and CSV  
- Hybrid retrieval, stock-CSV boosting, and metadata filters  
- Execution planner wiring (retrieval → analytics → reason → PDF/Excel)  
- Citation formatting and response layout (`response_formatter.py`)  
- Memory-based follow-up resolution  
- Classifier prompt JSON escaping and PDF/Excel modality overrides  
- Gemini client retries on 429 rate limits; model name updates (`gemini-1.5-pro` → `gemini-2.5-flash`)  
- Acceptance test suite and six sample conversations in `samples/`  
- Removal of optional web UI in favor of CLI-only submission  

The LLM is used where language understanding adds value; retrieval, routing, citations, and file generation are deterministic application logic.
