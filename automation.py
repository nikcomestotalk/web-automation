"""
Web Automation Script for GitLab CI/CD
Runs automation checks and generates HTML report
"""
import asyncio
import os
import sys
import argparse

from models import AutomationTest
from config import load_tests_from_config, load_tests_from_env
from runner import AutomationRunner


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Run web automation tests")
    parser.add_argument("--config", help="Path to JSON config file")
    parser.add_argument("--url", help="Single URL to test")
    parser.add_argument("--name", help="Test name (when using --url)", default="Automation Test")
    parser.add_argument("--output", help="Output directory for reports", default="reports")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode (default: True)")
    parser.add_argument("--visible", "--headed", action="store_true", help="Run browser in visible mode (see what's happening)")
    parser.add_argument("--browser", choices=["desktop", "mobile"], default="desktop", help="Browser viewport: desktop or mobile (default: desktop)")
    parser.add_argument("--device", help="Mobile device name (e.g., 'iPhone 13', 'Galaxy S21'). Only used when --browser=mobile")
    
    args = parser.parse_args()
    
    # Validate device argument
    if args.device and args.browser != "mobile":
        print("⚠️  Warning: --device is only used with --browser=mobile. Ignoring --device argument.")
        args.device = None
    
    # Determine headless mode: 
    # Priority: 1) --visible/--headed flag, 2) AUTOMATION_VISIBLE env var, 3) --headless flag, 4) default to True (headless)
    headless = True  # Default to headless mode
    
    if args.visible:
        # Explicit visible mode flag overrides everything (--visible or --headed both set args.visible)
        headless = False
        print("👁️  Running in VISIBLE mode (--visible/--headed flag detected)")
    elif os.getenv("AUTOMATION_VISIBLE", "").lower() in ("true", "1", "yes"):
        # Environment variable can also enable visible mode
        headless = False
        print("👁️  Running in VISIBLE mode (AUTOMATION_VISIBLE environment variable detected)")
    elif args.headless:
        # Explicit headless flag
        headless = True
        print("🖥️  Running in HEADLESS mode (--headless flag detected)")
    # else: already set to True by default above
    
    # Load tests
    if args.config:
        tests = load_tests_from_config(args.config)
    elif args.url:
        tests = [AutomationTest(name=args.name, url=args.url)]
    else:
        # Try environment variables first, then default config.json
        tests = load_tests_from_env()
        if not tests and os.path.exists("config.json"):
            print("📋 Loading tests from config.json...")
            tests = load_tests_from_config("config.json")
    
    if not tests:
        print("❌ No tests configured. Please provide --config, --url, set AUTOMATION_URL environment variable, or create config.json.")
        sys.exit(1)
    
    # Apply browser/device settings from command line arguments
    # This overrides config.json settings if provided
    browser_mode_set = args.browser  # Will be "desktop" or "mobile" (default is "desktop")
    
    if browser_mode_set == "mobile":
        # Mobile mode: use device from CLI or config, or default to iPhone 13
        device_used = None
        for test in tests:
            if args.device:
                # CLI device argument overrides config
                test.device = args.device
                test.viewport = None  # Clear viewport to use device defaults
                device_used = test.device
            elif test.device:
                # Use device from config.json if present
                device_used = test.device
            else:
                # No device in config and no CLI argument - use default
                test.device = "iPhone 13"
                test.viewport = None
                device_used = test.device
        print(f"📱 Browser mode: Mobile (device: {device_used})")
    else:
        # Desktop mode: clear any mobile settings
        print(f"🖥️  Browser mode: Desktop")
        for test in tests:
            if test.device:
                print(f"  ⚠️  Test '{test.name}' has device='{test.device}' in config, but --browser=desktop is set. Using desktop viewport.")
                test.device = None
            if test.viewport:
                # Allow custom desktop viewport from config
                viewport_width = test.viewport.get("width", 1920)
                if viewport_width < 1000:  # Likely a mobile viewport
                    print(f"  ⚠️  Test '{test.name}' has mobile-sized viewport in config, but --browser=desktop is set. Using desktop viewport.")
                    test.viewport = None
    
    # Run automation
    runner = AutomationRunner(tests, output_dir=args.output, headless=headless)
    if not headless:
        print("👁️  Running in VISIBLE mode - you will see the browser window")
        print("   Press Ctrl+C to stop if needed\n")
    else:
        print("🖥️  Running in HEADLESS mode (no browser window)\n")
    await runner.run_all_tests()
    
    # Generate report
    report_path = runner.save_report()
    
    # Check results
    failed_tests = [t for t in tests if t.status == "failed"]
    if failed_tests:
        print(f"\n❌ {len(failed_tests)} test(s) failed!")
        sys.exit(1)
    else:
        print(f"\n✅ All tests passed!")
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
