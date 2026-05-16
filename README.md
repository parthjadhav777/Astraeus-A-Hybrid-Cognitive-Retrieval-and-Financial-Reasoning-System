# Hybrid Financial Cognitive Retrieval System

This project is designed as a research-grade financial analyst assistant using a hybrid architecture for retrieval, structured reasoning, temporal analysis, and adaptive output generation.

## Project Goals

- Query-aware classification for financial analytics
- Hybrid retrieval combining BM25, dense embeddings, metadata filtering, and reranking
- Semantic chunking by section headers, tables, MD&A, and commentary
- Structured memory for follow-up query resolution
- Separation of retrieval, computation, and synthesis
- PDF/Excel export support for enterprise-style deliverables

## Workspace Overview

- `app/` — core application modules
- `data/` — source inputs (PDFs, Excel, CSV)
- `reports/` — generated report outputs
- `exports/` — exported spreadsheets and structured output files
- `notebooks/` — exploratory analysis and ingest prototypes
- `tests/` — unit and integration tests

## Initial Data Inputs

Detected dataset assets:
- `data/500209.csv`
- `data/ifrs-usd-press-release_q1.pdf`
- `data/ifrs-usd-press-release_q2.pdf`
- `data/ifrs-usd-press-release_q3.pdf`
- `data/ifrs-usd-press-release_q4.pdf`
- `data/infosys-ar-25.pdf`
- `data/investor-sheet.xls`

## Next Steps

1. Implement document ingestion and semantic chunking
2. Build hybrid retrieval pipeline with BM25 + embeddings + reranking
3. Add deterministic query classification and task decomposition
4. Create structured memory manager for follow-ups
5. Develop analytics engine for metric computation and time-series analysis
6. Build PDF/Excel generation for executive deliverables

## Run the Project

From the workspace root:

```bash
"c:/Users/Santosh Jadhav/Desktop/Auxo AI Assignment/.venv/Scripts/python.exe" app/main.py
```

Or, once Python is on PATH:

```bash
python app/main.py
```

## Tests

Run the validation suite with:

```bash
"c:/Users/Santosh Jadhav/Desktop/Auxo AI Assignment/.venv/Scripts/python.exe" -m unittest discover tests
```
