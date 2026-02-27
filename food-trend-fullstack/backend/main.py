"""
Hyper-Local Food Trend Agent - FastAPI Backend
Run: uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import json, os, uuid

from src.scraper import FoodTrendScraper
from src.analyzer import TrendAnalyzer
from src.recommender import DishRecommender
from src.reporter import TrendReporter

app = FastAPI(title="Food Trend Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

jobs: dict = {}
OUTPUTS_DIR = "outputs"
os.makedirs(OUTPUTS_DIR, exist_ok=True)


class AnalysisRequest(BaseModel):
    location: str = "New York"
    subreddits: Optional[List[str]] = None  # None = auto-detect from location


def run_pipeline(job_id: str, location: str, subreddits: list):
    try:
        jobs[job_id]["status"] = "running"

        jobs[job_id].update({"progress": 10, "message": f"Finding subreddits for {location}..."})
        scraper = FoodTrendScraper()

        # Pass location so scraper auto-detects city subreddits when subreddits=None
        posts = scraper.scrape_reddit(
            subreddits=subreddits if subreddits else None,
            limit=60,
            location=location
        )

        jobs[job_id].update({"progress": 40, "message": "Analyzing trends..."})
        analyzer = TrendAnalyzer()
        trends = analyzer.analyze(posts, location)

        jobs[job_id].update({"progress": 65, "message": "Generating AI recommendations..."})
        recommender = DishRecommender()
        recommendations = recommender.generate_recommendations(trends, location)

        jobs[job_id].update({"progress": 85, "message": "Building report..."})
        reporter = TrendReporter()
        report = reporter.create_report(location, trends, recommendations)

        report_path = f"{OUTPUTS_DIR}/report_{job_id}.json"
        with open(report_path, "w") as f:
            json.dump(report, f, indent=2)

        jobs[job_id].update({
            "status": "done",
            "progress": 100,
            "message": "Analysis complete!",
            "result": report
        })

    except Exception as e:
        jobs[job_id].update({"status": "error", "message": str(e)})


@app.get("/")
def root():
    return {"message": "Food Trend Agent API", "docs": "/docs"}


@app.get("/api/resolve-subreddits")
def resolve_subreddits(location: str = "New York"):
    """
    Preview which subreddits will be scraped for a location.
    Useful for showing users the local subreddits before they run analysis.
    """
    scraper = FoodTrendScraper()
    return scraper.resolve_subreddits(location)


@app.post("/api/analyze")
def start_analysis(req: AnalysisRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    jobs[job_id] = {"status": "pending", "progress": 0, "message": "Starting...", "result": None}
    # Pass subreddits=None to trigger auto-detect from location
    background_tasks.add_task(run_pipeline, job_id, req.location, req.subreddits)
    return {"job_id": job_id}


@app.get("/api/job/{job_id}")
def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


@app.get("/api/reports")
def list_reports():
    reports = []
    for fname in sorted(os.listdir(OUTPUTS_DIR), reverse=True):
        if fname.endswith(".json"):
            path = os.path.join(OUTPUTS_DIR, fname)
            with open(path) as f:
                data = json.load(f)
            meta = data.get("report_metadata", {})
            reports.append({
                "filename": fname,
                "location": meta.get("location", "Unknown"),
                "generated_at": meta.get("generated_at", ""),
                "week": meta.get("week", "")
            })
    return reports


@app.get("/api/reports/{filename}")
def get_report(filename: str):
    path = os.path.join(OUTPUTS_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Report not found")
    with open(path) as f:
        return json.load(f)
