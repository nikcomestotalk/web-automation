"""
Web Automation Service with Background Job Processing
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict
import uuid
import threading
from datetime import datetime
from enum import Enum
import asyncio
from playwright.async_api import async_playwright

app = FastAPI(title="Web Automation Service", version="1.0.0")

# Job status storage (in-memory, can be replaced with Redis/DB for production)
jobs: Dict[str, Dict] = {}


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class AutomationRequest(BaseModel):
    url: HttpUrl
    action: Optional[str] = "visit"  # Default action: just visit the URL
    timeout: Optional[int] = 30000  # Timeout in milliseconds
    screenshot: Optional[bool] = False  # Take screenshot
    wait_until: Optional[str] = "load"  # load, domcontentloaded, networkidle


class JobResponse(BaseModel):
    job_id: str
    status_url: str
    message: str


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    created_at: str
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    result: Optional[Dict] = None
    error: Optional[str] = None


async def run_automation_task(job_id: str, request: AutomationRequest):
    """Execute the web automation task in the background"""
    job = jobs[job_id]
    
    try:
        job["status"] = JobStatus.RUNNING
        job["started_at"] = datetime.utcnow().isoformat()
        
        # Initialize Playwright
        async with async_playwright() as p:
            # Launch browser (headless by default)
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                # Navigate to the URL
                await page.goto(str(request.url), wait_until=request.wait_until, timeout=request.timeout)
                
                # Get page information
                title = await page.title()
                url = page.url
                
                result = {
                    "url": url,
                    "title": title,
                    "status": "success"
                }
                
                # Take screenshot if requested
                if request.screenshot:
                    screenshot_path = f"screenshots/{job_id}.png"
                    await page.screenshot(path=screenshot_path, full_page=True)
                    result["screenshot"] = screenshot_path
                
                # Perform additional actions based on action type
                if request.action == "visit":
                    pass  # Already done
                elif request.action == "screenshot":
                    if not request.screenshot:
                        screenshot_path = f"screenshots/{job_id}.png"
                        await page.screenshot(path=screenshot_path, full_page=True)
                        result["screenshot"] = screenshot_path
                
                job["result"] = result
                job["status"] = JobStatus.COMPLETED
                job["completed_at"] = datetime.utcnow().isoformat()
                
            except Exception as e:
                job["status"] = JobStatus.FAILED
                job["error"] = str(e)
                job["completed_at"] = datetime.utcnow().isoformat()
            finally:
                await browser.close()
                
    except Exception as e:
        job["status"] = JobStatus.FAILED
        job["error"] = str(e)
        job["completed_at"] = datetime.utcnow().isoformat()


def run_background_task(job_id: str, request: AutomationRequest):
    """Wrapper to run async automation task in background thread"""
    asyncio.run(run_automation_task(job_id, request))


@app.post("/automation/start", response_model=JobResponse)
async def start_automation(request: AutomationRequest):
    """
    Start a web automation job
    Returns job ID and status check URL
    """
    job_id = str(uuid.uuid4())
    
    # Initialize job record
    jobs[job_id] = {
        "job_id": job_id,
        "status": JobStatus.PENDING,
        "created_at": datetime.utcnow().isoformat(),
        "request": request.dict(),
        "result": None,
        "error": None,
        "started_at": None,
        "completed_at": None
    }
    
    # Start background task
    thread = threading.Thread(target=run_background_task, args=(job_id, request))
    thread.daemon = True
    thread.start()
    
    return JobResponse(
        job_id=job_id,
        status_url=f"/automation/status/{job_id}",
        message="Automation job started successfully"
    )


@app.get("/automation/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Check the status of an automation job
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = jobs[job_id]
    return JobStatusResponse(
        job_id=job["job_id"],
        status=job["status"],
        created_at=job["created_at"],
        started_at=job.get("started_at"),
        completed_at=job.get("completed_at"),
        result=job.get("result"),
        error=job.get("error")
    )


@app.get("/automation/jobs")
async def list_jobs():
    """
    List all jobs
    """
    return {"jobs": list(jobs.values())}


@app.delete("/automation/jobs/{job_id}")
async def delete_job(job_id: str):
    """
    Delete a job record
    """
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    del jobs[job_id]
    return {"message": "Job deleted successfully"}


@app.get("/")
async def root():
    """
    Health check endpoint
    """
    return {
        "service": "Web Automation Service",
        "status": "running",
        "version": "1.0.0",
        "endpoints": {
            "start_automation": "POST /automation/start",
            "check_status": "GET /automation/status/{job_id}",
            "list_jobs": "GET /automation/jobs",
            "delete_job": "DELETE /automation/jobs/{job_id}"
        }
    }

