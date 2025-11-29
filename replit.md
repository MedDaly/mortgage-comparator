# Mortgage Comparator (Comparateur de prêts immobiliers)

## Overview
A FastAPI web application for comparing mortgage loans.

## Tech Stack
- **Backend**: Python 3.11 with FastAPI
- **Templating**: Jinja2
- **Server**: Uvicorn

## Project Structure
```
├── main.py              # FastAPI application entry point
├── templates/
│   └── index.html       # Main HTML template
├── requirements.txt     # Python dependencies
└── replit.md           # This file
```

## Running the Application
Click the **Run** button or execute:
```bash
uvicorn main:app --host 0.0.0.0 --port 5000 --reload
```

## Development
- The app runs on port 5000
- Auto-reload is enabled for development
- Edit files and changes will reflect automatically
