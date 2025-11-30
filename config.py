"""
Configuration loading functions
"""
import os
import json
from typing import List
from models import AutomationTest


def load_tests_from_config(config_path: str) -> List[AutomationTest]:
    """Load test configuration from JSON file"""
    with open(config_path, "r") as f:
        config = json.load(f)
    
    tests = []
    default_cookies_file = "cookies.txt"  # Default cookies file
    
    for test_config in config.get("tests", []):
        # Use cookies_file from config, or default to cookies.txt if it exists
        cookies_file = test_config.get("cookies_file")
        if not cookies_file and os.path.exists(default_cookies_file):
            cookies_file = default_cookies_file
        
        test = AutomationTest(
            name=test_config.get("name", "Unnamed Test"),
            url=test_config.get("url"),
            steps=test_config.get("steps", []),
            checks=test_config.get("checks", []),
            cookies_file=cookies_file,
            headers=test_config.get("headers", {}),
            device=test_config.get("device"),
            viewport=test_config.get("viewport")
        )
        tests.append(test)
    
    return tests


def load_tests_from_env() -> List[AutomationTest]:
    """Load test configuration from environment variables"""
    # Support both single URL and JSON format
    test_url = os.getenv("AUTOMATION_URL")
    test_name = os.getenv("AUTOMATION_NAME", "Automation Test")
    
    if test_url:
        return [AutomationTest(name=test_name, url=test_url)]
    
    # Try JSON format from environment
    tests_json = os.getenv("AUTOMATION_TESTS")
    if tests_json:
        config = json.loads(tests_json)
        tests = []
        for test_config in config.get("tests", []):
            test = AutomationTest(
                name=test_config.get("name", "Unnamed Test"),
                url=test_config.get("url"),
                checks=test_config.get("checks", [])
            )
            tests.append(test)
        return tests
    
    return []

