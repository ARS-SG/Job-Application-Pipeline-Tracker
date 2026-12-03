from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from supabase import create_client, Client
from dotenv import load_dotenv
import os

app = FastAPI(title="GradPath API")
app.mount("/static", StaticFiles(directory="static"), name="static")

VALID_STAGES = {"Interested", "Applied", "Interviewing", "Offer", "Rejected"}

#Connect to Supabase (Storing data in Supabase)

#Get data from dotenv files
load_dotenv()

#Get Supabase url and keys
url=os.getenv("NEXT_PUBLIC_SUPABASE_URL")
key=os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")

supabase: Client=create_client(url, key)

try:
    #Test connection to Supabase
    response=supabase.table("Jobs").select("*").execute()
    print("Supabase connection successful. Retrieved data:", response.data)
except Exception as e:
    print("Error connecting to Supabase:", e)




class ApplicationCreate(BaseModel):
    role: str
    company: str
    stage: str = "Interested"
    follow_up: Optional[str] = None


class ApplicationUpdate(BaseModel):
    stage: Optional[str] = None
    follow_up: Optional[str] = None


#Display index.html file
@app.get("/")
def serve_index():
    return FileResponse("static/index.html")


@app.get("/api/applications")
def list_applications():
    jobs_table = supabase.table("Jobs").select("*").execute()
    return jobs_table.data


@app.post("/api/applications", status_code=201)
def create_application(payload: ApplicationCreate):
    if payload.stage not in VALID_STAGES:
        raise HTTPException(status_code=400, detail="Invalid stage")

    new_app = {
        "role": payload.role.strip(),
        "company": payload.company.strip(),
        "stage": payload.stage,
        "follow_up": payload.follow_up or None,
    }


    #Eror handling for Supabase insertion
    try:
        new_row=supabase.table("Jobs").insert(new_app).execute()
        print("Successfully inserted application:", new_app)
    except Exception as e:
        print("Error inserting:", e)
        raise HTTPException(status_code=500, detail="Error inserting application")
    return new_row.data[0]




@app.patch("/api/applications/{app_id}")
def update_application(app_id: int, payload: ApplicationUpdate):
    changes = payload.model_dump(exclude_none=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Nothing to update")
    if "stage" in changes and changes["stage"] not in VALID_STAGES:
        raise HTTPException(status_code=400, detail="Invalid stage")

    result = supabase.table("Jobs").update(changes).eq("id", app_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Application not found")
    return result.data[0]


@app.delete("/api/applications/{app_id}", status_code=204)
def delete_application(app_id: int):
    #Check for item's existence first
    found = supabase.table("Jobs").select("id").eq("id", app_id).execute()
    if not found.data:
        raise HTTPException(status_code=404, detail="Application not found")

    #Then delete 
    supabase.table("Jobs").delete().eq("id",app_id).execute()
