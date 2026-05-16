import unittest
from pathlib import Path
from app.ingestion.csv_parser import CSVParser
from app.ingestion.excel_parser import ExcelParser
from app.ingestion.pdf_parser import PDFParser


class TestIngestion(unittest.TestCase):
    def test_csv_discovery(self):
        csv_parser = CSVParser()
        files = csv_parser.discover_files()
        self.assertTrue(all(Path(f).suffix == ".csv" for f in files))

    def test_excel_discovery(self):
        excel_parser = ExcelParser()
        files = excel_parser.discover_files()
        self.assertTrue(all(Path(f).suffix in {".xls", ".xlsx"} for f in files))

    def test_pdf_discovery(self):
        pdf_parser = PDFParser()
        files = pdf_parser.discover_files()
        self.assertTrue(all(Path(f).suffix == ".pdf" for f in files))


if __name__ == "__main__":
    unittest.main()
