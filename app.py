from pathlib import Path

from fastapi import FastAPI
from jobfeed.feed import load, search

app = FastAPI(
    title="BEEP Job Feed API",
    description="Fresher job search API",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "jobs.json"


@app.get("/")
def home():
    return {"message": "BEEP Job Feed API is running"}


@app.get("/jobs")
def get_jobs(
    city: str = None,
    q: str = None,
    fresher_only: bool = True
):
    jobs = load(str(DATA_FILE))

    results = search(
        jobs,
        city=city,
        role_contains=q,
        fresher_only=fresher_only
    )

    return {
        "total": len(results),
        "jobs": results
    }