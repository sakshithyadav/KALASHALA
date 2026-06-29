# Kalashala – TS EAPCET College Predictor

Kalashala is a Python application that helps TS EAPCET students predict eligible engineering colleges based on rank, category, gender, counselling phase, and branch preferences. It uses a Flask REST API backend, a Streamlit dashboard frontend, and SQLite for persistent storage.

## Project Overview

Students enter their counselling details and preferred branches. The application queries cutoff data stored in SQLite and returns colleges where the student's rank meets or beats the recorded cutoff for the selected filters.

The project follows a layered architecture: controllers handle HTTP, services contain business logic, repositories access the database, and models define data structures.

## Features

- College prediction by rank, gender, category, counselling phase, and branch codes
- REST API for programmatic access and frontend integration
- Streamlit dashboard with search, sorting, metric cards, and CSV export
- SQLite database with automatic CSV seeding on first run
- PDF import pipeline for official cutoff data (`scripts/import_pdf.py`)
- Database reload utility (`scripts/reload_database.py`)

## Tech Stack

| Layer | Technology |
|-------|------------|
| Programming Language | Python 3 |
| Frontend | Streamlit |
| Backend | Flask (REST API) |
| Database | SQLite |
| Data Processing | pdfplumber, CSV |
| Configuration | `config.py`, environment variables |

## Installation

1. Clone or extract the project and open a terminal in the project root:

```bash
cd KALASHALA
```

2. Create and activate a virtual environment (recommended):

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Project Structure

```
KALASHALA/
│
├── app.py                  # Flask application entry point
├── streamlit_app.py        # Streamlit frontend
├── config.py               # Paths and environment settings
├── constants.py            # Branch codes, categories, genders, phases
├── requirements.txt
├── README.md
│
├── controllers/
│   └── api_controller.py   # REST API routes
│
├── services/
│   ├── college_service.py
│   └── data_loader_service.py
│
├── repositories/
│   └── college_repository.py
│
├── models/
│   ├── college.py
│   └── prediction_request.py
│
├── database/
│   └── db.py
│
├── data/
│   ├── colleges.csv        # Seed data
│   └── kalashala.db        # SQLite database (created on first run)
│
└── scripts/
    ├── import_pdf.py
    └── reload_database.py
```

## API Endpoints

### GET `/api/health`

Returns API health status.

**Response example:**

```json
{
  "status": "UP",
  "application": "KALASHALA"
}
```

### GET `/api/options`

Returns dropdown values for the prediction form.

**Response example:**

```json
{
  "branches": ["CSE", "ECE", "..."],
  "categories": ["OC", "BC-A", "..."],
  "genders": ["Male", "Female"],
  "phases": ["First Phase", "Second Phase", "Final Phase"]
}
```

### POST `/api/predict`

Accepts a JSON body and returns matching colleges.

**Request example:**

```json
{
  "rank": 12345,
  "gender": "Male",
  "category": "OC",
  "phase": "First Phase",
  "branches": ["CSE", "ECE"]
}
```

**Success response example:**

```json
{
  "success": true,
  "count": 12,
  "colleges": [
    {
      "id": 1,
      "college_name": "Example College",
      "college_code": "ECOL",
      "branch_name": "Computer Science",
      "branch_code": "CSE",
      "place": "Hyderabad",
      "district": "Hyderabad",
      "cutoff_rank": 15000,
      "fee": 120000,
      "gender": "Male",
      "category": "OC",
      "phase": "First Phase"
    }
  ]
}
```

Additional endpoints: `/api/branches`, `/api/categories`, `/api/genders`, `/api/phases`, `/api/colleges`.

## Running Flask Backend

Start the REST API server:

```bash
python app.py
```

The API runs at `http://127.0.0.1:5000` by default. Override the port with the `PORT` environment variable.

Verify the backend:

```bash
curl http://127.0.0.1:5000/api/health
```

## Running Streamlit Frontend

In a **separate terminal**, with the Flask backend already running:

```bash
streamlit run streamlit_app.py
```

The dashboard opens at `http://localhost:8501`. Set `API_BASE_URL` if the backend is not on the default host:

```bash
set API_BASE_URL=http://127.0.0.1:5000   # Windows
streamlit run streamlit_app.py
```

## Data Management

### Seed data

On first run, `data/colleges.csv` is loaded into `data/kalashala.db` if the database is empty.

### Import from PDF

1. Place the official cutoff PDF at `data/eapcet_cutoffs.pdf`
2. Run `python scripts/import_pdf.py`
3. Run `python scripts/reload_database.py`

See `data/HOW_TO_ADD_PDF.md` for column and format details.

### CSV columns

```
college_name,college_code,branch_name,branch_code,place,district,cutoff_rank,fee,gender,category,phase
```

Delete `data/kalashala.db` and restart the app to reload from CSV.

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5000` | Flask server port |
| `FLASK_DEBUG` | `1` | Enable Flask debug mode when set to `1` |
| `SECRET_KEY` | dev key | Flask secret key |
| `API_BASE_URL` | `http://127.0.0.1:5000` | Backend URL for Streamlit |

## Future Improvements

- User accounts and saved prediction history
- Historical cutoff trends and analytics charts
- Admin panel for data uploads and validation
- Docker Compose setup for one-command deployment
- Automated tests for API and prediction logic
- Deployment to cloud hosting with HTTPS and production configuration

## License

Use and modify this project for educational and personal counselling guidance. Replace sample data with official TS EAPCET cutoff data before production use.
