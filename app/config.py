from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
EXPORTS_DIR = BASE_DIR / "exports"
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
LOG_DIR = BASE_DIR / "logs"

GOOGLE_API_KEY_ENV = "GOOGLE_API_KEY"
GEMINI_MODEL = "gemini-2.5-flash"

INGESTION_CONFIG = {
    "pdf": {
        "source_dir": DATA_DIR,
        "file_patterns": ["*.pdf"],
    },
    "excel": {
        "source_dir": DATA_DIR,
        "file_patterns": ["*.xls", "*.xlsx"],
    },
    "csv": {
        "source_dir": DATA_DIR,
        "file_patterns": ["*.csv"],
    },
}

QUERY_TAXONOMY = [
    "factual_lookup",
    "metric_computation",
    "comparative_analysis",
    "trend_analysis",
    "executive_summary",
    "root_cause_analysis",
    "report_generation",
    "export_request",
    "followup_query",
]
