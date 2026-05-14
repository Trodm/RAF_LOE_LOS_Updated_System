# RAF LOE & LOS Calculation and Reporting System

A GitHub-ready first full-stack version for RAF medico-legal actuarial automation.

## Core capabilities

- Read Industrial Psychologist Reports in PDF, DOCX and text formats.
- Extract education, employment, pre-morbid, post-morbid, earnings, retirement and contingency information.
- Generate RAF-style earnings descriptions from IP reports.
- Calculate Loss of Earnings using a dedicated LOE calculation window.
- Calculate Loss of Support using a dedicated LOS calculation window.
- Produce actuarial reports in Microsoft Word and PDF format.
- Learn from previous Industrial Psychologist reports.
- Learn from previous LOE Excel calculation models.
- Store learning records for future model improvement.
- Provide a React web interface and FastAPI backend.

## Important actuarial note

This is a production-ready software foundation, but the calculation formulas must be reviewed and validated by an actuary before live medico-legal use. The current LOE/LOS engines are configurable first-version engines intended to be extended with your firm's exact Excel calculation logic, RAF cap tables, tax tables, mortality tables, contingency approach and report templates.

## Technology stack

- Frontend: React + Vite
- Backend: FastAPI
- Database: SQLite by default, PostgreSQL-ready
- Reporting: python-docx and ReportLab
- Document extraction: pdfplumber, python-docx, pandas/openpyxl
- Deployment: Docker, Docker Compose, GitHub Actions

## Run locally with Docker

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

## Run backend manually

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Run frontend manually

```bash
cd frontend
npm install
npm run dev
```

## First-time GitHub deployment for Trodm

Create a GitHub repository named:

```text
RAF_LOE_LOS_Updated_System
```

Then run:

```bash
git init
git add .
git commit -m "Initial updated RAF LOE LOS actuarial system"
git branch -M main
git remote add origin https://github.com/Trodm/RAF_LOE_LOS_Updated_System.git
git push -u origin main
```

## Render deployment

### Backend Web Service

- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Frontend Static Site

- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Publish directory: `dist`
- Environment variable: `VITE_API_URL=https://your-backend-url.onrender.com`

## Main API endpoints

- `POST /cases` create a case
- `POST /documents/upload/{case_id}` upload and read IP report
- `POST /learning/upload-loe-excel` ingest previous LOE Excel model
- `POST /earnings-description/{case_id}` generate earnings description
- `POST /calculate/loe` calculate Loss of Earnings
- `POST /calculate/los` calculate Loss of Support
- `POST /reports/generate` generate Word and PDF actuarial report
- `GET /download/{filename}` download generated report

## AI learning design

The system stores structured learning records from:

- Previous Industrial Psychologist reports
- Previous LOE Excel calculation models
- Previous actuarial reports
- User corrections
- Final approved calculations

These records are intended to improve:

- IP report extraction
- Earnings description drafting
- LOE assumptions
- LOS assumptions
- Calculation consistency
- Actuarial report writing style

## Recommended next production upgrades

1. Add PostgreSQL production database.
2. Add authentication and role-based access.
3. Add your exact Word actuarial report templates.
4. Add your exact LOE Excel formula mapping.
5. Add RAF cap, tax, CPI and mortality table modules.
6. Add local LLM/Ollama or OpenAI document intelligence.
7. Add audit logs and approval workflow.
8. Add SharePoint and Microsoft Teams integrations.
