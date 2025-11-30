# Code Structure

This document explains the refactored code structure of the automation project.

## Overview

The codebase has been refactored from a single large `automation.py` file (1338 lines) into multiple, well-organized modules with clear responsibilities.

## Module Structure

### 1. `models.py` - Data Models
**Purpose**: Defines data structures for tests

- `AutomationTest` class - Represents a single automation test with its configuration and results

**Key Features**:
- Test configuration (name, URL, steps, checks, cookies, headers)
- Test status tracking (pending, running, passed, failed)
- Result storage (screenshot, video, page info)
- Duration calculation

---

### 2. `utils.py` - Utility Functions
**Purpose**: Provides helper functions for common operations

**Functions**:
- `normalize_cookie_domain(domain: str)` - Normalizes domain to `.example.com` format for cookie subdomain matching
- `read_cookie_header_from_file(cookies_file: str)` - Reads cookie string from file

**Key Features**:
- Domain normalization for cookie setting
- Cookie file parsing

---

### 3. `config.py` - Configuration Loading
**Purpose**: Handles loading test configurations from various sources

**Functions**:
- `load_tests_from_config(config_path: str)` - Loads tests from JSON config file
- `load_tests_from_env()` - Loads tests from environment variables

**Key Features**:
- JSON config file parsing
- Environment variable support
- Default cookie file handling

---

### 4. `browser.py` - Browser Management
**Purpose**: Manages browser context, cookies, headers, and routing

**Class**: `BrowserManager`

**Key Methods**:
- `create_context_options()` - Creates browser context with video recording and headers
- `setup_permissions()` - Configures automatic permission granting
- `setup_route_interception()` - Sets up route interception for headers/cookies
- `setup_response_listener()` - Handles response interception for cookie management
- `start_periodic_cookie_reset()` - Periodically resets cookies
- `setup_cookies()` - Initial cookie setup and clearing
- `prepare_headers_and_cookies()` - Prepares headers and cookies from config
- `get_cookie_domain()` - Gets normalized cookie domain
- `inject_cookie_consent_accept()` - Auto-accepts cookie consent banners
- `reset_cookies_from_config()` - Resets cookies to configured values

**Key Features**:
- Comprehensive cookie management
- Header injection for all requests (including AJAX)
- Automatic permission granting
- Cookie consent auto-acceptance
- Video recording setup

---

### 5. `step_executor.py` - Step Execution
**Purpose**: Executes individual automation steps

**Class**: `StepExecutor`

**Key Methods**:
- `execute_step()` - Executes a single automation step (fill, click, wait, navigate, etc.)
- `try_selectors()` - Tries multiple selectors until one works

**Key Features**:
- Support for multiple selector types (by_text, by_placeholder, by_role, CSS selectors)
- Radio button handling (force click for covered/already-checked elements)
- Resilient page load waiting
- Cookie reset after navigation steps

---

### 6. `reporter.py` - Report Generation
**Purpose**: Generates HTML reports

**Class**: `Reporter`

**Key Methods**:
- `generate_html_report()` - Generates HTML report string
- `save_report()` - Saves HTML report to file

**Key Features**:
- Beautiful HTML report with CSS styling
- Test summary statistics
- Screenshot and video display
- Error message display
- Responsive design

---

### 7. `runner.py` - Test Runner
**Purpose**: Orchestrates test execution

**Class**: `AutomationRunner`

**Key Methods**:
- `run_test()` - Executes a single test
- `run_all_tests()` - Executes all tests
- `run_checks()` - Executes test checks
- `save_video_from_path()` - Saves video file after test
- `save_report()` - Saves HTML report

**Key Features**:
- Coordinates browser setup, step execution, and reporting
- Handles test lifecycle (start, execution, cleanup)
- Screenshot capture
- Video recording and saving
- Error handling and status tracking

---

### 8. `automation.py` - Main Entry Point
**Purpose**: CLI entry point and orchestration

**Function**: `main()`

**Key Features**:
- Argument parsing (--config, --url, --name, --output, --headless, --visible)
- Test loading from config/environment
- Test execution coordination
- Exit code handling (0 for success, 1 for failure)

---

## File Sizes

| File | Lines | Purpose |
|------|-------|---------|
| `automation.py` | ~60 | Main entry point |
| `models.py` | ~25 | Data models |
| `utils.py` | ~60 | Utility functions |
| `config.py` | ~50 | Configuration loading |
| `browser.py` | ~350 | Browser management |
| `step_executor.py` | ~200 | Step execution |
| `reporter.py` | ~250 | HTML report generation |
| `runner.py` | ~270 | Test orchestration |
| **Total** | **~1265** | **Well-organized modules** |

## Benefits of This Structure

1. **Separation of Concerns**: Each module has a single, clear responsibility
2. **Maintainability**: Easy to find and modify specific functionality
3. **Testability**: Each module can be tested independently
4. **Reusability**: Components can be reused in other projects
5. **Readability**: Much easier to understand the codebase
6. **Scalability**: Easy to add new features without bloating existing files

## Import Structure

```
automation.py (main)
  ├── models.py
  ├── config.py
  │   └── models.py
  └── runner.py
      ├── models.py
      ├── browser.py
      │   └── utils.py
      ├── step_executor.py
      │   └── browser.py
      └── reporter.py
          └── models.py
```

## Usage

The refactored code maintains the same CLI interface:

```bash
# Run with config file
python3 automation.py --config config.json

# Run with single URL
python3 automation.py --url https://example.com --name "My Test"

# Run in visible mode
python3 automation.py --config config.json --visible

# Run with custom output directory
python3 automation.py --config config.json --output reports
```

All functionality remains the same - only the internal structure has been improved!

