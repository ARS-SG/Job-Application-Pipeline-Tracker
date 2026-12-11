from collections.abc import Iterator
import logging
import os
import ssl
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import httpx
from pydantic import BaseModel
from supabase import Client, ClientOptions, create_client
from supabase_auth.errors import (
    AuthApiError,
    AuthInvalidJwtError,
    AuthRetryableError,
    AuthSessionMissingError,
)

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="GradPath API")
app.mount("/static", StaticFiles(directory="static"), name="static")

VALID_STAGES = {"Interested", "Applied", "Interviewing", "Offer", "Rejected"}

#Connect to Supabase (Storing data in Supabase)

#Get data from dotenv files
load_dotenv()

#Get Supabase url and keys
url=os.getenv("NEXT_PUBLIC_SUPABASE_URL")
key=os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
if not url or not key:
    raise RuntimeError(
        "Missing NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY in environment"
    )

# Use the OS certificate store so httpx/supabase trusts locally installed CAs
# on Windows rather than only certifi's CA bundle.
ssl_context = ssl.create_default_context()


def build_supabase_client() -> tuple[Client, httpx.Client]:
    """Create a Supabase client backed by an httpx client using the OS trust store."""
    http_client = httpx.Client(verify=ssl_context)
    client = create_client(url, key, options=ClientOptions(httpx_client=http_client))
    return client, http_client


supabase, _supabase_http_client = build_supabase_client()


class ApplicationCreate(BaseModel):
    role: str
    company: str
    stage: str = "Interested"
    follow_up: Optional[str] = None


class ApplicationUpdate(BaseModel):
    stage: Optional[str] = None
    follow_up: Optional[str] = None

#When signed in, switch to jobs.html page
@app.get("/jobs")
def to_job_page():
    return FileResponse("static/jobs.html")


#Display index.html file
@app.get("/")
def serve_index():
    return FileResponse("static/index.html")


def get_user_client(authorization: Optional[str] = Header(None)) -> Iterator[Client]:
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    #Token verification
    try:
        supabase.auth.get_user(token)
    except (AuthApiError, AuthInvalidJwtError, AuthSessionMissingError) as e:
        if "invalid api key" in str(e).lower():
            logger.error("Supabase API key rejected during token verification: %s", e)
            raise HTTPException(status_code=500, detail="Server authentication configuration error")
        logger.warning("Token verification failed: %s", e)
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    except AuthRetryableError as e:
        logger.error("Supabase auth request failed: %s", e)
        raise HTTPException(status_code=503, detail="Authentication service unavailable")
    except Exception:
        logger.exception("Unexpected error during token verification")
        raise HTTPException(status_code=500, detail="Authentication check failed")

    user_client, http_client = build_supabase_client()
    user_client.postgrest.auth(token)
    try:
        yield user_client
    finally:
        http_client.close()


@app.get("/api/applications")
def list_applications(db: Client=Depends(get_user_client)):
    jobs_table = db.table("Jobs").select("*").execute()
    return jobs_table.data


@app.post("/api/applications", status_code=201)
def create_application(payload: ApplicationCreate,db: Client=Depends(get_user_client)):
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
        new_row=db.table("Jobs").insert(new_app).execute()
        print("Successfully inserted application:", new_app)
    except Exception as e:
        print("Error inserting:", e)
        raise HTTPException(status_code=500, detail="Error inserting application")
    return new_row.data[0]




@app.patch("/api/applications/{app_id}")
def update_application(app_id: int, payload: ApplicationUpdate, db: Client=Depends(get_user_client)):
    changes = payload.model_dump(exclude_none=True)
    if not changes:
        raise HTTPException(status_code=400, detail="Nothing to update")
    if "stage" in changes and changes["stage"] not in VALID_STAGES:
        raise HTTPException(status_code=400, detail="Invalid stage")

    result = db.table("Jobs").update(changes).eq("id", app_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Application not found")
    return result.data[0]


@app.delete("/api/applications/{app_id}", status_code=204)
def delete_application(app_id: int,db: Client=Depends(get_user_client)):
    #Check for item's existence first
    found = db.table("Jobs").select("id").eq("id", app_id).execute()
    if not found.data:
        raise HTTPException(status_code=404, detail="Application not found")

    #Then delete 
    db.table("Jobs").delete().eq("id",app_id).execute()
