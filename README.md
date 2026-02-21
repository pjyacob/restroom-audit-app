# Restroom Audit App 🧹

A mobile-friendly janitorial restroom auditing application for DC 6062.

## Features

- 📋 1-5 rating scale for cleanliness audits
- 📱 Mobile-friendly responsive design
- 📊 Dashboard with stats and recent audits
- 🔍 Filter audits by auditor, area, date
- 🖨️ Print-friendly audit reports

## Rating Scale

| Rating | Label | Description |
|--------|-------|-------------|
| 1 | Spotless and Organized | Everything clean and in place |
| 2 | Neat and Tidy | Organized and stacked properly |
| 3 | A Little Messy | Slightly disorganized but mostly clean |
| 4 | A Bit Dirty | Dirty or stained but mostly clean |
| 5 | Very Unclean | Extremely dirty and neglected |

## Tech Stack

- **Backend:** FastAPI + SQLAlchemy
- **Frontend:** HTMX + Tailwind CSS
- **Database:** SQLite

## Local Development

```bash
uv venv
.venv/Scripts/activate
uv pip install -r requirements.txt
uvicorn main:app --reload
```

## Deployment

Deploy to Railway, Render, or any platform that supports Python.
