"""
Import TS EAPCET cutoff PDF into data/colleges.csv

Usage:
  python scripts/import_pdf.py "C:\\path\\to\\TS-EAPCET-2022-First-Phase-Ranks.pdf"
  python scripts/import_pdf.py   (uses data/eapcet_cutoffs.pdf if present)
"""

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

try:
    import pdfplumber
except ImportError:
    print("Install dependencies first:  pip install pdfplumber")
    sys.exit(1)

from config import COLLEGES_CSV, DATA_DIR

DEFAULT_PDF = DATA_DIR / "eapcet_cutoffs.pdf"
RAW_OUTPUT = DATA_DIR / "raw_from_pdf.csv"

REQUIRED_COLUMNS = [
    "college_name",
    "college_code",
    "branch_name",
    "branch_code",
    "place",
    "district",
    "cutoff_rank",
    "fee",
    "gender",
    "category",
    "phase",
]

# PDF columns: category + gender -> header suffix in PDF
RANK_COLUMN_RULES = [
    ("OC", "Male", ["oc boys", "oc\nboys"]),
    ("OC", "Female", ["oc girls", "oc\ngirls"]),
    ("BC-A", "Male", ["bc_a boys", "bc_a\nboys", "bc a boys"]),
    ("BC-A", "Female", ["bc_a girls", "bc_a\ngirls", "bc a girls"]),
    ("BC-B", "Male", ["bc_b boys", "bc_b\nboys"]),
    ("BC-B", "Female", ["bc_b girls", "bc_b\ngirls"]),
    ("BC-C", "Male", ["bc_c boys", "bc_c\nboys"]),
    ("BC-C", "Female", ["bc_c girls", "bc_c\ngirls"]),
    ("BC-D", "Male", ["bc_d boys", "bc_d\nboys"]),
    ("BC-D", "Female", ["bc_d girls", "bc_d\ngirls"]),
    ("BC-E", "Male", ["bc_e boys", "bc_e\nboys"]),
    ("BC-E", "Female", ["bc_e girls", "bc_e\ngirls"]),
    ("SC", "Male", ["sc boys", "sc\nboys"]),
    ("SC", "Female", ["sc girls", "sc\ngirls"]),
    ("ST", "Male", ["st boys", "st\nboys"]),
    ("ST", "Female", ["st girls", "st\ngirls"]),
    ("EWS", "Male", ["ews gen ou", "ews\ngen ou"]),
    ("EWS", "Female", ["ews girls ou", "ews\ngirls ou"]),
]

def normalize_header(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").replace("\n", " ").strip().lower())


def clean_rank(value) -> int | None:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if not text or text in ("-", "NA", "N/A", "--", "0"):
        return None
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else None


def map_base_columns(headers: list[str]) -> dict[str, int]:
    """Exact header matching so 'branch' does not match 'branch name'."""
    exact_map = {
        "college_code": {"inst code", "institute code", "college code"},
        "college_name": {"institute name", "institution name", "college name"},
        "place": {"place", "location"},
        "district": {"dist", "district"},
        "branch_code": {"branch", "br code", "branch code"},
        "branch_name": {"branch name", "course name"},
        "fee": {"tuition fee", "fee", "tuition fees"},
    }
    mapping = {}
    for index, header in enumerate(headers):
        normalized = normalize_header(header)
        for field, names in exact_map.items():
            if normalized in names and field not in mapping:
                mapping[field] = index
    return mapping


def map_rank_columns(headers: list[str]) -> list[tuple[int, str, str]]:
    """Return list of (column_index, category, gender)."""
    found = []
    normalized_headers = [normalize_header(h) for h in headers]

    for category, gender, patterns in RANK_COLUMN_RULES:
        for index, header in enumerate(normalized_headers):
            if any(pattern in header or header in pattern for pattern in patterns):
                found.append((index, category, gender))
                break

    return found


def parse_ts_eapcet_table(table: list[list[str]], phase: str) -> list[dict]:
    if len(table) < 2:
        return []

    headers = table[0]
    base_cols = map_base_columns(headers)
    rank_cols = map_rank_columns(headers)

    if "college_code" not in base_cols or not rank_cols:
        return []

    rows_out = []
    for data_row in table[1:]:
        if len(data_row) < len(headers):
            data_row = data_row + [""] * (len(headers) - len(data_row))

        college_code = data_row[base_cols["college_code"]].strip()
        if not college_code or college_code.upper() == "INST CODE":
            continue

        college_name = data_row[base_cols.get("college_name", 0)].strip()
        place = data_row[base_cols.get("place", 0)].strip()
        district = data_row[base_cols.get("district", 0)].strip()
        branch_code = data_row[base_cols.get("branch_code", 0)].strip()
        branch_name = data_row[base_cols.get("branch_name", 0)].strip().replace("\n", " ")
        fee_text = data_row[base_cols["fee"]].strip() if "fee" in base_cols else "0"
        fee_digits = re.sub(r"[^\d]", "", fee_text)
        fee = int(fee_digits) if fee_digits else 0

        for col_index, category, gender in rank_cols:
            rank = clean_rank(data_row[col_index] if col_index < len(data_row) else None)
            if rank is None:
                continue

            rows_out.append(
                {
                    "college_name": college_name,
                    "college_code": college_code,
                    "branch_name": branch_name,
                    "branch_code": branch_code,
                    "place": place,
                    "district": district,
                    "cutoff_rank": rank,
                    "fee": fee,
                    "gender": gender,
                    "category": category,
                    "phase": phase,
                }
            )

    return rows_out


def extract_all_rows(pdf_path: Path, phase: str) -> list[dict]:
    all_rows = []
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        for page_num, page in enumerate(pdf.pages, start=1):
            for table in page.extract_tables() or []:
                rows = parse_ts_eapcet_table(table, phase)
                all_rows.extend(rows)
            print(f"  Page {page_num}/{total_pages} processed")
    return all_rows


def detect_phase_from_filename(name: str) -> str:
    lower = name.lower()
    if "second" in lower:
        return "Second Phase"
    if "final" in lower:
        return "Final Phase"
    return "First Phase"


def main():
    args = [arg for arg in sys.argv[1:] if arg != "--append"]
    append_mode = "--append" in sys.argv

    if args:
        pdf_path = Path(args[0])
    elif DEFAULT_PDF.exists():
        pdf_path = DEFAULT_PDF
    else:
        print("Usage: python scripts/import_pdf.py <path-to-pdf> [--append]")
        sys.exit(1)

    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        sys.exit(1)

    phase = detect_phase_from_filename(pdf_path.name)
    print(f"Reading: {pdf_path.name}")
    print(f"Phase: {phase}")
    if append_mode:
        print("Mode: append to existing CSV")

    rows = extract_all_rows(pdf_path, phase)
    if not rows:
        print("No data extracted. Check PDF format.")
        sys.exit(1)

    existing_rows = []
    if append_mode and COLLEGES_CSV.exists():
        with COLLEGES_CSV.open(encoding="utf-8", newline="") as file:
            existing_rows = list(csv.DictReader(file))

    all_rows = existing_rows + rows

    with COLLEGES_CSV.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"\nSuccess: added {len(rows):,} rows ({phase})")
    print(f"Total in CSV: {len(all_rows):,} rows -> {COLLEGES_CSV}")
    print("Run:  python scripts/reload_database.py")
    print("Then: python app.py")


if __name__ == "__main__":
    main()
