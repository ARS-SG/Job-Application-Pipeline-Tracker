# GradPath — Job Application & Networking Pipeline Tracker

A lightweight, full-stack Kanban and pipeline tracker built specifically for graduate software engineering job hunting. Track roles across application stages, manage follow-up dates, link LinkedIn contacts, version cover letters, and monitor response-rate analytics.

## Features

- **Drag-and-Drop Kanban Pipeline:** Move applications seamlessly across `Interested`, `Applied`, `Interviewing`, `Offer`, and `Rejected` stages.
- **Follow-Up Tracking:** Set and view follow-up reminders directly on each application card.
- **RESTful FastAPI Backend:** Clean CRUD endpoints with Pydantic request validation and interactive Swagger documentation (`/docs`).
- **Planned / In Progress:**
  - Persistent PostgreSQL storage via Supabase
  - Cover letter version tagging & LinkedIn contact linking
  - Pipeline analytics dashboard (response rates & stage conversion breakdown)

## Tech Stack

- **Frontend:** Vanilla HTML5, CSS3, JavaScript (ES6+, Fetch API, HTML Drag & Drop API)
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Database (Target):** PostgreSQL (Supabase)

## Project Structure

```text
Job-Application-Pipeline-Tracker/
├── main.py              # FastAPI application & REST endpoints
├── static/
│   └── index.html       # Frontend Kanban board & modal UI
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.10+

### Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/Job-Application-Pipeline-Tracker.git
   cd Job-Application-Pipeline-Tracker
   ```

2. **Create and activate a virtual environment**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install fastapi uvicorn
   ```

4. **Run the development server**
   ```bash
   uvicorn main:app --reload
   ```

5. **Open the app**
   - **Web UI:** [http://127.0.0.1:8000](http://127.0.0.1:8000)
   - **Interactive API Docs (Swagger):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the frontend application |
| `GET` | `/api/applications` | Retrieve all tracked applications |
| `POST` | `/api/applications` | Create a new job application |
| `PATCH` | `/api/applications/{id}` | Update an application's stage or follow-up date |
| `DELETE` | `/api/applications/{id}` | Delete an application |