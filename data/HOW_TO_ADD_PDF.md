# Add previous year EAPCET data from PDF

## Step 1 — Copy your PDF

Save your cutoff PDF as:

```
KALASHALA/data/eapcet_cutoffs.pdf
```

## Step 2 — Install tools (one time)

```bash
pip install -r requirements.txt
```

## Step 3 — Import PDF → CSV

```bash
cd KALASHALA
python scripts/import_pdf.py
```

This creates:
- `data/raw_from_pdf.csv` — raw tables (for checking)
- `data/colleges.csv` — data used by the app (if columns match)

## Step 4 — Reload the database

```bash
python scripts/reload_database.py
python app.py
```

## If import does not work automatically

Some TG counselling PDFs are:
- **Scanned images** → use Excel/CSV export instead, or OCR
- **Wide tables** (OC, BC-A, BC-C as separate columns) → the script tries to expand these
- **Different column names** → open `raw_from_pdf.csv` and share the header row with us

### Manual CSV (always works)

Create `data/colleges.csv` with these columns:

```
college_name,college_code,branch_name,branch_code,place,district,cutoff_rank,fee,gender,category,phase
```

Then run `python scripts/reload_database.py`.
