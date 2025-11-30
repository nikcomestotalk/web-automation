"""
Main automation runner that orchestrates test execution
"""
import asyncio
import os
import shutil
from datetime import datetime
from typing import List
from urllib.parse import urlparse
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

from models import AutomationTest
from browser import BrowserManager
from step_executor import StepExecutor
from reporter import Reporter


class AutomationRunner:
    """Main automation runner"""
    
    def __init__(self, tests: List[AutomationTest], output_dir: str = "reports", headless: bool = True):
        self.tests = tests
        self.output_dir = output_dir
        self.headless = headless
        self.screenshots_dir = os.path.join(output_dir, "screenshots")
        self.videos_dir = os.path.join(output_dir, "videos")
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.videos_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Initialize managers
        self.browser_manager = BrowserManager(self.videos_dir)
        self.reporter = Reporter(self.tests, self.output_dir)
    
    async def run_checks(self, page, test: AutomationTest):
        """Execute all checks for a test"""
        if not test.checks:
            return
        
        print(f"  Running {len(test.checks)} check(s)...")
        for check in test.checks:
            check_name = check.get("name", "Unknown check")
            check_type = check.get("type", "exists")
            selector = check.get("selector")
            
            if check_type == "exists":
                element = await page.query_selector(selector)
                if not element:
                    raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
            
            elif check_type == "text":
                element = await page.query_selector(selector)
                if not element:
                    raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                text = await element.inner_text()
                
                # Check if we need to check for multiple texts
                expected_texts = check.get("expected_texts", [])
                expected_text = check.get("expected_text")
                
                if expected_texts:
                    # Check multiple texts
                    missing_texts = []
                    for expected in expected_texts:
                        if expected not in text:
                            missing_texts.append(expected)
                    if missing_texts:
                        raise Exception(f"Check '{check_name}' failed: Expected texts not found: {', '.join(missing_texts)}")
                elif expected_text:
                    # Check single text
                    if expected_text not in text:
                        raise Exception(f"Check '{check_name}' failed: Expected text '{expected_text}' not found in '{text}'")
            
            elif check_type == "visible":
                element = await page.query_selector(selector)
                if not element:
                    raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                is_visible = await element.is_visible()
                if not is_visible:
                    raise Exception(f"Check '{check_name}' failed: Element '{selector}' is not visible")
            
            elif check_type == "url":
                # Check if URL contains expected text or matches expected URL
                current_url = page.url
                expected_url = check.get("expected_url")
                expected_url_contains = check.get("expected_url_contains")
                
                if expected_url:
                    if current_url != expected_url:
                        raise Exception(f"Check '{check_name}' failed: Expected URL '{expected_url}' but got '{current_url}'")
                elif expected_url_contains:
                    if expected_url_contains not in current_url:
                        raise Exception(f"Check '{check_name}' failed: Expected URL to contain '{expected_url_contains}' but got '{current_url}'")
                else:
                    raise Exception(f"Check '{check_name}' failed: URL check requires 'expected_url' or 'expected_url_contains'")
            
            elif check_type == "number" or check_type == "numeric":
                # Check numeric values with comparison operators
                element = await page.query_selector(selector)
                if not element:
                    raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                
                text = await element.inner_text()
                # Extract number from text (remove currency symbols, commas, etc.)
                import re
                numbers = re.findall(r'\d+(?:\.\d+)?', text.replace(',', ''))
                if not numbers:
                    raise Exception(f"Check '{check_name}' failed: No numeric value found in element text: '{text}'")
                
                # Get the first number (usually the main price/amount)
                element_value = float(numbers[0])
                
                # Check for comparison operations
                min_value = check.get("min_value")
                max_value = check.get("max_value")
                equals_value = check.get("equals_value")
                greater_than = check.get("greater_than")
                less_than = check.get("less_than")
                
                if min_value is not None:
                    if element_value < min_value:
                        raise Exception(f"Check '{check_name}' failed: Value {element_value} is less than minimum {min_value}")
                
                if max_value is not None:
                    if element_value > max_value:
                        raise Exception(f"Check '{check_name}' failed: Value {element_value} is greater than maximum {max_value}")
                
                if equals_value is not None:
                    if abs(element_value - equals_value) > 0.01:  # Allow small floating point differences
                        raise Exception(f"Check '{check_name}' failed: Value {element_value} does not equal {equals_value}")
                
                if greater_than is not None:
                    if element_value <= greater_than:
                        raise Exception(f"Check '{check_name}' failed: Value {element_value} is not greater than {greater_than}")
                
                if less_than is not None:
                    if element_value >= less_than:
                        raise Exception(f"Check '{check_name}' failed: Value {element_value} is not less than {less_than}")
    
    async def save_video_from_path(self, video_path_to_save: str, test: AutomationTest):
        """Save video file from path after context closes"""
        try:
            # Wait a moment for video file to be finalized
            await asyncio.sleep(0.5)
            
            # Check if video file exists
            if os.path.exists(video_path_to_save):
                test_video_path = os.path.join(self.videos_dir, f"{test.name.replace(' ', '_')}.webm")
                if video_path_to_save != test_video_path:
                    # Move/rename the video file
                    if os.path.exists(test_video_path):
                        os.remove(test_video_path)  # Remove if exists
                    shutil.move(video_path_to_save, test_video_path)
                    test.video = test_video_path
                    test.result["video"] = test_video_path
                    print(f"  🎥 Video saved: {test_video_path}")
                else:
                    test.video = test_video_path
                    test.result["video"] = test_video_path
                    print(f"  🎥 Video saved: {test_video_path}")
            else:
                print(f"  ⚠️  Warning: Video file not found at {video_path_to_save}")
        except Exception as e:
            print(f"  ⚠️  Warning: Could not save video: {e}")
            import traceback
            traceback.print_exc()
    
    async def run_test(self, test: AutomationTest):
        """Execute a single automation test"""
        test.status = "running"
        test.start_time = datetime.now()
        
        try:
            async with async_playwright() as p:
                headless_mode = self.headless
                if not headless_mode:
                    print(f"  👁️  Running in visible mode (you can see the browser)")
                browser = await p.chromium.launch(headless=headless_mode, slow_mo=500 if not headless_mode else 0)
                
                # Parse domain from URL
                parsed_url = urlparse(test.url)
                domain = parsed_url.netloc
                base_url = f"{parsed_url.scheme}://{domain}"
                
                # Get cookie domain and prepare headers
                cookie_domain = self.browser_manager.get_cookie_domain(test.url)
                extra_headers, cookie_header, user_agent = self.browser_manager.prepare_headers_and_cookies(test)
                
                # Create context options
                context_options = self.browser_manager.create_context_options(test, cookie_header, user_agent, extra_headers)
                context = await browser.new_context(**context_options)
                
                # Set up browser features
                self.browser_manager.setup_permissions(context)
                self.browser_manager.setup_route_interception(context, extra_headers, cookie_header)
                
                page = await context.new_page()
                
                # Set up response listener and periodic cookie reset
                self.browser_manager.setup_response_listener(page, context, cookie_header, cookie_domain)
                reset_task = self.browser_manager.start_periodic_cookie_reset(context, cookie_header, cookie_domain)
                
                # Create a check runner function for inline checks in steps
                async def run_single_check_inline(page, check_dict):
                    """Run a single check - used for inline checks in steps"""
                    check_name = check_dict.get("name", "Unknown check")
                    check_type = check_dict.get("type", "exists")
                    selector = check_dict.get("selector")
                    
                    if check_type == "exists":
                        element = await page.query_selector(selector)
                        if not element:
                            raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                        print(f"      ✅ Check passed: {check_name}")
                    
                    elif check_type == "text":
                        element = await page.query_selector(selector)
                        if not element:
                            raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                        text = await element.inner_text()
                        
                        expected_texts = check_dict.get("expected_texts", [])
                        expected_text = check_dict.get("expected_text")
                        
                        if expected_texts:
                            missing_texts = []
                            for expected in expected_texts:
                                if expected not in text:
                                    missing_texts.append(expected)
                            if missing_texts:
                                raise Exception(f"Check '{check_name}' failed: Expected texts not found: {', '.join(missing_texts)}")
                        elif expected_text:
                            if expected_text not in text:
                                raise Exception(f"Check '{check_name}' failed: Expected text '{expected_text}' not found in element text '{text[:100]}...'")
                        print(f"      ✅ Check passed: {check_name}")
                    
                    elif check_type == "visible":
                        element = await page.query_selector(selector)
                        if not element:
                            raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                        is_visible = await element.is_visible()
                        if not is_visible:
                            raise Exception(f"Check '{check_name}' failed: Element '{selector}' is not visible")
                        print(f"      ✅ Check passed: {check_name}")
                    
                    elif check_type == "url":
                        current_url = page.url
                        expected_url = check_dict.get("expected_url")
                        expected_url_contains = check_dict.get("expected_url_contains")
                        
                        if expected_url:
                            if current_url != expected_url:
                                raise Exception(f"Check '{check_name}' failed: Expected URL '{expected_url}' but got '{current_url}'")
                        elif expected_url_contains:
                            if expected_url_contains not in current_url:
                                raise Exception(f"Check '{check_name}' failed: Expected URL to contain '{expected_url_contains}' but got '{current_url}'")
                        else:
                            raise Exception(f"Check '{check_name}' failed: URL check requires 'expected_url' or 'expected_url_contains'")
                        print(f"      ✅ Check passed: {check_name}")
                    
                    elif check_type == "number" or check_type == "numeric":
                        element = await page.query_selector(selector)
                        if not element:
                            raise Exception(f"Check '{check_name}' failed: Element '{selector}' not found")
                        
                        text = await element.inner_text()
                        import re
                        numbers = re.findall(r'\d+(?:\.\d+)?', text.replace(',', ''))
                        if not numbers:
                            raise Exception(f"Check '{check_name}' failed: No numeric value found in element text: '{text}'")
                        
                        element_value = float(numbers[0])
                        
                        min_value = check_dict.get("min_value")
                        max_value = check_dict.get("max_value")
                        equals_value = check_dict.get("equals_value")
                        greater_than = check_dict.get("greater_than")
                        less_than = check_dict.get("less_than")
                        
                        if min_value is not None and element_value < min_value:
                            raise Exception(f"Check '{check_name}' failed: Value {element_value} is less than minimum {min_value}")
                        if max_value is not None and element_value > max_value:
                            raise Exception(f"Check '{check_name}' failed: Value {element_value} is greater than maximum {max_value}")
                        if equals_value is not None and abs(element_value - equals_value) > 0.01:
                            raise Exception(f"Check '{check_name}' failed: Value {element_value} does not equal {equals_value}")
                        if greater_than is not None and element_value <= greater_than:
                            raise Exception(f"Check '{check_name}' failed: Value {element_value} is not greater than {greater_than}")
                        if less_than is not None and element_value >= less_than:
                            raise Exception(f"Check '{check_name}' failed: Value {element_value} is not less than {less_than}")
                        print(f"      ✅ Check passed: {check_name} (value: {element_value})")
                
                # Initialize step executor with check runner
                step_executor = StepExecutor(self.browser_manager, check_runner=run_single_check_inline)
                
                try:
                    # Grant all permissions for this origin
                    context.grant_permissions(['geolocation', 'notifications', 'camera', 'microphone', 'persistent-storage', 'clipboard-read', 'clipboard-write'], origin=base_url)
                    print(f"  ✅ Granted all permissions for {domain}")
                    
                    # Set up cookies
                    await self.browser_manager.setup_cookies(page, context, cookie_header, cookie_domain, base_url)
                    
                    # Navigate to the actual URL
                    if test.url != base_url:
                        print(f"  Navigating to {test.url}...")
                        await page.goto(test.url, wait_until="load", timeout=30000)
                    else:
                        # Reload to ensure cookies are properly applied
                        await page.reload(wait_until="load", timeout=30000)
                    
                    # Auto-accept cookie consent again after navigation
                    await self.browser_manager.accept_cookie_consent_after_navigation(page)
                    
                    # Execute steps
                    if test.steps:
                        print(f"  Executing {len(test.steps)} step(s)...")
                        for i, step in enumerate(test.steps, 1):
                            try:
                                await step_executor.execute_step(page, step, context=context, cookie_header=cookie_header, cookie_domain=cookie_domain)
                            except Exception as e:
                                # Check if step is optional - if so, skip it instead of failing
                                if step.get("optional", False):
                                    print(f"    ⚠️  Step {i} is optional and failed - skipping: {step.get('name', 'Unknown')}")
                                    print(f"      Error: {str(e)[:100]}...")
                                    continue  # Skip this step and continue with next one
                                else:
                                    raise Exception(f"Step {i} failed: {step.get('name', 'Unknown')} - {str(e)}")
                    
                    # Perform checks
                    await self.run_checks(page, test)
                    
                    # Get page information
                    title = await page.title()
                    final_url = page.url
                    
                    test.result = {
                        "url": final_url,
                        "title": title,
                        "status_code": 200
                    }
                    
                    # Take screenshot
                    screenshot_path = os.path.join(self.screenshots_dir, f"{test.name.replace(' ', '_')}.png")
                    await page.screenshot(path=screenshot_path, full_page=True)
                    test.screenshot = screenshot_path
                    test.result["screenshot"] = screenshot_path
                    
                    test.status = "passed"
                    
                except PlaywrightTimeoutError as e:
                    raise Exception(f"Timeout error: {str(e)}")
                finally:
                    # Cancel the periodic cookie reset task before closing browser
                    try:
                        reset_task.cancel()
                        try:
                            await reset_task
                        except asyncio.CancelledError:
                            pass
                    except:
                        pass
                    
                    # Get video path before closing context
                    video_path_to_save = None
                    try:
                        if page.video:
                            video_path_to_save = await page.video.path()
                            print(f"  🎥 Video will be saved at: {video_path_to_save}")
                    except Exception as e:
                        print(f"  ⚠️  Warning: Could not get video path: {e}")
                    
                    # Close context first (this finalizes the video)
                    await context.close()
                    
                    # Save video after context closes (video is finalized now)
                    if video_path_to_save:
                        await self.save_video_from_path(video_path_to_save, test)
                    
                    await browser.close()
                    
        except Exception as e:
            test.status = "failed"
            test.error = str(e)
            print(f"  ❌ Test failed: {test.error}")
        
        finally:
            test.end_time = datetime.now()
            duration = test.calculate_duration()
            status_icon = "✅" if test.status == "passed" else "❌"
            print(f"  {status_icon} {test.name}: {test.status} ({duration:.2f}s)")
    
    async def run_all_tests(self):
        """Run all automation tests"""
        print(f"\n🚀 Starting automation tests ({len(self.tests)} tests)...\n")
        
        for test in self.tests:
            print(f"Running: {test.name}")
            await self.run_test(test)
        
        print(f"\n📊 Test execution completed\n")
    
    def save_report(self):
        """Save HTML report to file"""
        return self.reporter.save_report()

