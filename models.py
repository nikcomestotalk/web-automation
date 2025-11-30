"""
Test model classes for web automation
"""
from typing import List, Dict, Optional
from datetime import datetime


class AutomationTest:
    """Represents a single automation test"""
    def __init__(self, name: str, url: str, steps: List[Dict] = None, checks: List[Dict] = None, 
                 cookies_file: Optional[str] = None, headers: Optional[Dict] = None,
                 device: Optional[str] = None, viewport: Optional[Dict] = None):
        self.name = name
        self.url = url
        self.steps = steps or []
        self.checks = checks or []
        self.cookies_file = cookies_file
        self.headers = headers or {}
        self.device = device  # e.g., "iPhone 13", "Galaxy S21", "iPad Pro", or custom
        self.viewport = viewport  # Custom viewport: {"width": 375, "height": 812}
        self.status = "pending"
        self.error = None
        self.result = {}
        self.screenshot = None
        self.video = None
        self.start_time = None
        self.end_time = None

    def calculate_duration(self) -> float:
        """Calculate test duration in seconds"""
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0

