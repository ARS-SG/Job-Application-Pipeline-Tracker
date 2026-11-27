from typing import Optional
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

app = FastAPI(title="GradPath API")
app.mount("/static", StaticFiles(directory="static"), name="static")

VALID_STAGES = {"Interested", "Applied", "Interviewing", "Offer", "Rejected"}

# Temporary in-memory store (resets when server restarts; swap for Supabase later)
applications_db: list[dict] = []


class ApplicationCreate(BaseModel):
    role: str
    company: str
    stage: str = "Interested"
    followUp: Optional[str] = ""


class ApplicationUpdate(BaseModel):
    stage: Optional[str] = None
    followUp: Optional[str] = None


@app.get("/")
def serve_index():
    return FileResponse("static/index.html")


@app.get("/api/applications")
def list_applications():
    return applications_db


@app.post("/api/applications", status_code=201)
def create_application(payload: ApplicationCreate):
    if payload.stage not in VALID_STAGES:
        raise HTTPException(status_code=400, detail="Invalid stage")

    new_app = {
        "id": str(uuid4()),
        "role": payload.role.strip(),
        "company": payload.company.strip(),
        "stage": payload.stage,
        "followUp": payload.followUp or "",
    }
    applications_db.append(new_app)
    return new_app


@app.patch("/api/applications/{app_id}")
def update_application(app_id: str, payload: ApplicationUpdate):
    for item in applications_db:
        if item["id"] == app_id:
            if payload.stage is not None:
                if payload.stage not in VALID_STAGES:
                    raise HTTPException(status_code=400, detail="Invalid stage")
                item["stage"] = payload.stage
            if payload.followUp is not None:
                item["followUp"] = payload.followUp
            return item
    raise HTTPException(status_code=404, detail="Application not found")


@app.delete("/api/applications/{app_id}", status_code=204)
def delete_application(app_id: str):
    global applications_db
    original_len = len(applications_db)
    applications_db = [item for item in applications_db if item["id"] != app_id]
    if len(applications_db) == original_len:
        raise HTTPException(status_code=404, detail="Application not found")