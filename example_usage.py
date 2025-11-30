"""
Example script demonstrating how to use the Web Automation Service API
"""
import requests
import time
import json

BASE_URL = "http://localhost:8000"


def start_automation_job(url: str, screenshot: bool = False):
    """Start an automation job"""
    response = requests.post(
        f"{BASE_URL}/automation/start",
        json={
            "url": url,
            "screenshot": screenshot,
            "timeout": 30000,
            "wait_until": "load"
        }
    )
    response.raise_for_status()
    return response.json()


def check_job_status(job_id: str):
    """Check the status of a job"""
    response = requests.get(f"{BASE_URL}/automation/status/{job_id}")
    response.raise_for_status()
    return response.json()


def wait_for_completion(job_id: str, poll_interval: int = 2, max_wait: int = 60):
    """Wait for a job to complete"""
    start_time = time.time()
    
    while True:
        status = check_job_status(job_id)
        
        if status["status"] in ["completed", "failed"]:
            return status
        
        if time.time() - start_time > max_wait:
            raise TimeoutError(f"Job {job_id} did not complete within {max_wait} seconds")
        
        time.sleep(poll_interval)


if __name__ == "__main__":
    print("Starting automation job...")
    
    # Start a job
    job_response = start_automation_job("https://example.com", screenshot=True)
    job_id = job_response["job_id"]
    status_url = job_response["status_url"]
    
    print(f"Job started with ID: {job_id}")
    print(f"Status URL: {BASE_URL}{status_url}")
    
    # Check status immediately
    print("\nInitial status:")
    initial_status = check_job_status(job_id)
    print(json.dumps(initial_status, indent=2))
    
    # Wait for completion
    print("\nWaiting for job to complete...")
    final_status = wait_for_completion(job_id)
    
    print("\nFinal status:")
    print(json.dumps(final_status, indent=2))
    
    if final_status["status"] == "completed":
        print("\n✅ Job completed successfully!")
        if "screenshot" in final_status.get("result", {}):
            print(f"Screenshot saved: {final_status['result']['screenshot']}")
    else:
        print(f"\n❌ Job failed: {final_status.get('error', 'Unknown error')}")

