# Hybrid Financial Intelligence Retrieval System

An analyst-oriented financial intelligence assistant for Infosys FY26 documents. The system combines hybrid retrieval, structured reasoning, temporal metadata awareness, conversational memory, and automatic output selection (Markdown, PDF, or Excel).

## What it does

- Answers questions across **all 7 provided documents** (5 PDFs, 1 Excel, 1 CSV)
- **Cites sources** on every answer
- Handles **follow-up questions** (e.g. "Why did it decline?" after a margin comparison) with temporal metadata and quarter-aware retrieval for sequential financial analysis
- Chooses output format automatically: quick answers → Markdown; reports → PDF; data exports → Excel
- Uses **Google Gemini** for classification and analysis (with a local fallback if the API is unavailable)
- **Retrieval quality** is validated using cross-document factual and follow-up benchmark questions

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Query (CLI / API)                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Query Routing  │
                    │  (Classifier)   │
                    └────────┬────────┘
                    ┌────────┴────────┐
                    │                 │
           ┌────────▼────────┐  ┌─────▼──────────┐
           │  Stock/Metric   │  │  Document Q&A  │
           │   Analysis      │  │   Retrieval    │
           └────────┬────────┘  └─────┬──────────┘
                    │                 │
         ┌──────────┴─────────────────┴──────────┐
         │                                        │
    ┌────▼─────┐  ┌────────────┐  ┌───────────┐ │
    │  BM25    │  │  Vector    │  │ Reranking │ │
    │ Retrieval│  │  Embeddings│  │ + Fusion  │ │
    └────┬─────┘  └────┬───────┘  └─────┬─────┘ │
         │             │                 │       │
         └─────────────┴─────────────────┘       │
                      │                          │
         ┌────────────▼────────────┐             │
         │  Evidence Builder       │             │
         │  (Cross-doc Reasoning)  │             │
         └────────────┬────────────┘             │
                      │                          │
    ┌─────────────────┴──────────────────────────┘
    │
    ├─ Temporal Metadata (Quarter Awareness)
    │  + Conversation Memory
    │
┌──▼────────────────────────────────────────┐
│  Response Synthesizer                      │
│  (Evidence-based Answer Generation)        │
└──┬─────────────────────────────────────────┘
   │
   ├─► Format Selection (Markdown/PDF/Excel)
   │
   └─► Output with Citations & References
```

## Project structure

```text
app/
  main.py              # CLI entry point
  api.py               # Optional REST API (not required for submission)
  ingestion/           # PDF, Excel, CSV parsers + semantic chunking
  retrieval/           # BM25 + embeddings + reranking
  reasoning/           # Classifier, planner, synthesis
  memory/              # Follow-up resolution
  analytics/           # Stock/metric computations
  outputs/             # PDF and Excel generators
  llm/                 # Gemini client
data/                  # Source documents (7 files)
samples/               # 6 submission sample conversations
reports/               # Generated PDFs
exports/               # Generated Excel files
tests/                 # Unit and acceptance tests
```

## Prerequisites

- Python 3.10+
- Windows / macOS / Linux

## Setup

```powershell
cd "C:\Users\Santosh Jadhav\Desktop\Auxo AI Assignment"
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root (do **not** commit it):

```env
GOOGLE_API_KEY=your_key_from_https://aistudio.google.com/apikey
```

Or set the variable in the shell:

```powershell
$env:GOOGLE_API_KEY = "your_key_here"
```

## Run (CLI)

**Interactive chat** (recommended):

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv\Scripts\python.exe -m app.main
```

Type your question, then follow-ups. Type `exit` to quit.

**Single question:**

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv\Scripts\python.exe -m app.main "What was Q3 revenue?"
```

**Another script entry:**

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv\Scripts\python.exe scripts\run_query.py "Compare Q2 and Q4 operating margins"
```

Indexes semantically chunked financial sections and tables for optimized retrieval (first startup: 3–5 minutes; subsequent queries are faster).

## Response format

Every answer is structured as:

1. **Answer to Your Question** — direct response  
2. **Supporting Analysis** — evidence-based interpretation  
3. **Sources & Citations** — numbered references with document names and excerpts  
4. **Download** — path to PDF/Excel when applicable  

## Sample conversations 

Six sample conversations are in [`samples/`](samples/):

| ID | Type | Topic |
|----|------|--------|
| `01_pdf_fy26_executive_summary` | PDF | FY26 executive summary |
| `02_pdf_margin_trend_review` | PDF | Q1–Q4 margin trend review |
| `03_pdf_investment_briefing` | PDF | FY26 investment briefing |
| `04_excel_employee_trends` | Excel | Employee headcount trends |
| `05_excel_revenue_pl_metrics` | Excel | Quarterly P&L metrics |
| `06_excel_margin_comparison` | Excel | Q2 vs Q4 margin comparison |

Each folder entry has a `.md` transcript; files are in `samples/artifacts/`.

To regenerate with Gemini (needs API quota):

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv\Scripts\python.exe scripts\generate_sample_conversations.py
```

## Tests

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv\Scripts\python.exe -m unittest discover tests -v
```

Acceptance check (assignment requirements):

```powershell
.venv\Scripts\python.exe scripts\acceptance_test.py
```

## Data files

Expected in `data/`:

- `infosys-ar-25.pdf`
- `ifrs-usd-press-release_q1.pdf` … `q4.pdf`
- `investor-sheet.xls`
- `500209.csv`

## Configuration

| Variable | Purpose |
|----------|---------|
| `GOOGLE_API_KEY` | Gemini API key |
| Model | `gemini-2.5-flash` in `app/config.py` |


## Further reading

See [REFLECTION.md](REFLECTION.md) for design choices, limitations, and tools used.
