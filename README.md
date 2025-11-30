# Web Automation Framework for GitLab CI/CD

A powerful, flexible web automation framework that runs in GitLab CI/CD pipelines. Perform web automation checks, test user flows, and generate beautiful HTML reports that can be viewed directly in GitLab.

**Perfect for:**
- End-to-end testing of web applications
- Smoke tests in CI/CD pipelines
- Automated regression testing
- User flow validation
- Visual regression testing

## Features

- 🔄 **GitLab CI/CD Integration** - Runs automatically in pipelines
- 📊 **HTML Reports** - Beautiful, detailed reports viewable in GitLab
- 🌐 **Web Automation** - Uses Playwright for reliable browser automation
- 📸 **Screenshots** - Automatic screenshots for all tests
- 🎥 **Video Recording** - Record test execution videos
- ✅ **Pipeline Integration** - Pipeline passes only when all tests pass
- 🎯 **Flexible Configuration** - JSON config or environment variables
- 📱 **Mobile Testing** - Test in desktop or mobile viewports
- 🔧 **Easy Setup** - Simple configuration, works out of the box

## Quick Start

### 1. Setup Your GitLab Project

1. Copy this repository to your GitLab project
2. Copy the example configuration:
   ```bash
   cp config.example.json config.json
   ```
3. Edit `config.json` with your test configuration
4. **Push to trigger the pipeline automatically**, OR
5. **Manually trigger it anytime** from GitLab UI (CI/CD → Pipelines → Run pipeline)

### 2. Configure Your Tests

Edit `config.json` with your test configuration:

```json
{
  "tests": [
    {
      "name": "Homepage Check",
      "url": "https://example.com",
      "checks": [
        {
          "name": "Page loads successfully",
          "type": "exists",
          "selector": "body"
        },
        {
          "name": "Title contains text",
          "type": "text",
          "selector": "h1",
          "expected_text": "Welcome"
        }
      ]
    }
  ]
}
```

See `config.example.json` for more examples.

### 3. Run the Pipeline

The pipeline will:
1. Install dependencies
2. Install Playwright browsers
3. Run automation tests
4. Generate HTML report
5. **Pass only if all tests pass**
6. Make report available as a GitLab artifact

## Viewing Results in GitLab

1. Go to your GitLab project → **CI/CD** → **Pipelines**
2. Click on a pipeline run
3. Click on the **automation** job
4. In the job details, find the **Browse** button under **Job artifacts**
5. Open `reports/report.html` to view the full HTML report

GitLab will automatically serve the HTML file, and you can view it directly in your browser!

## Configuration Options

### Using config.json (Recommended)

Create a `config.json` file in the project root. See `config.example.json` for detailed examples.

### Using Environment Variables

Set these in GitLab CI/CD variables or in `.gitlab-ci.yml`:

- `AUTOMATION_URL` - Single URL to test
- `AUTOMATION_NAME` - Test name (when using AUTOMATION_URL)

Or use JSON format:

```bash
export AUTOMATION_TESTS='{"tests": [{"name": "Test", "url": "https://example.com"}]}'
```

### Check Types

1. **exists** - Verify element exists on page
   ```json
   {
     "name": "Element exists",
     "type": "exists",
     "selector": ".my-class"
   }
   ```

2. **text** - Verify element contains text
   ```json
   {
     "name": "Text check",
     "type": "text",
     "selector": "h1",
     "expected_text": "Welcome"
   }
   ```

3. **visible** - Verify element is visible
   ```json
   {
     "name": "Element visible",
     "type": "visible",
     "selector": ".button"
   }
   ```

4. **url** - Verify URL contains expected path
   ```json
   {
     "name": "URL check",
     "type": "url",
     "expected_url_contains": "/dashboard"
   }
   ```

5. **number/numeric** - Verify numeric values
   ```json
   {
     "name": "Price check",
     "type": "number",
     "selector": ".price",
     "greater_than": 0,
     "less_than": 1000
   }
   ```

## Running Locally

### Prerequisites

```bash
# Recommended: Use virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
playwright install chromium
```

**Note**: If you encounter build errors (especially with Python 3.14+), see [INSTALL.md](INSTALL.md) for troubleshooting.

Or use the setup script:
```bash
./setup.sh
```

### Run Tests

```bash
# Using config.json (headless mode - default)
python3 automation.py --config config.json

# Using single URL
python3 automation.py --url https://example.com --name "My Test"

# Custom output directory
python3 automation.py --config config.json --output my-reports

# Run in visible mode (see browser window - great for debugging!)
python3 automation.py --config config.json --visible
```

**💡 Tip**: Use `--visible` or `--headed` flag to watch the automation happen live. See [VISIBLE_MODE.md](VISIBLE_MODE.md) for details.

View the report:
```bash
open reports/report.html
```

## GitLab CI/CD Configuration

The `.gitlab-ci.yml` file is already configured. Key features:

- **Manual trigger available** - Anyone can click "Run pipeline" in GitLab UI
- **Automatic execution** on push to main/master, merge requests, schedules, or API triggers
- **Artifact retention** for 30 days
- **Screenshot storage** in reports
- **Pipeline status** reflects test results (pass/fail)

📖 **See [GITLAB_PIPELINE_GUIDE.md](GITLAB_PIPELINE_GUIDE.md) for detailed instructions on running pipelines.**

🔍 **See [DEPENDENCY_CHECKS.md](DEPENDENCY_CHECKS.md) for information about automatic dependency installation and verification.**

📝 **See [PIPELINE_INPUTS.md](PIPELINE_INPUTS.md) for information about pipeline variables and inputs (hint: none required!).**

### Manual Pipeline Trigger 🎯

**Anyone with access to the GitLab repository can manually run the pipeline!**

This is perfect for:
- ✅ Testing changes before deploying
- ✅ Verifying everything is working correctly
- ✅ Running on-demand health checks

**How to manually trigger the pipeline:**

1. Go to your GitLab project
2. Navigate to **CI/CD** → **Pipelines** (left sidebar)
3. Click the blue **"Run pipeline"** button (top right)
4. Select the branch you want to test (usually `main` or `master`)
5. Click **"Run pipeline"** again

The pipeline will:
- Install all dependencies automatically
- Run all automation tests from `config.json`
- Generate an HTML report
- Show ✅ **passed** if all tests pass, or ❌ **failed** if any test fails
- Make the report available as an artifact for 30 days

**View results:**
- Click on the pipeline run
- Click on the **automation** job
- Click **"Browse"** under **Job artifacts**
- Open `reports/report.html` to see the full report with screenshots and videos

### Scheduled Pipelines

To run automation on a schedule:
1. Go to **CI/CD** → **Schedules**
2. Click **New schedule**
3. Set interval (e.g., daily, weekly)
4. Save

## Report Features

The HTML report includes:

- ✅ **Summary Dashboard** - Total tests, passed/failed, duration
- 📋 **Detailed Test Results** - Full details for each test
- 🖼️ **Screenshots** - Visual confirmation of page state
- 🎥 **Videos** - Recorded test execution (if enabled)
- ⏱️ **Timing Information** - Duration for each test
- 🔗 **Direct Links** - Click to visit tested URLs
- 🎨 **Beautiful UI** - Professional, readable design

## Pipeline Behavior

- **All tests pass** → Pipeline status: ✅ **passed**
- **Any test fails** → Pipeline status: ❌ **failed**

This ensures your deployment or workflow only continues when automation validates everything is working correctly.

## Example Use Cases

### 1. Pre-deployment Validation

Run automation before deploying to production:
- Check staging environment is accessible
- Verify critical pages load
- Validate key functionality

### 2. Post-deployment Verification

After deployment:
- Verify production site is up
- Check critical user flows
- Ensure no regressions

### 3. Scheduled Health Checks

Daily/weekly checks:
- Monitor site availability
- Track page load times
- Verify content updates

## Troubleshooting

### Tests fail unexpectedly

- Check network connectivity in GitLab runners
- Verify URLs are accessible from runner
- Review timeout settings (default 30 seconds)

### Screenshots not appearing

- Ensure `reports/` directory is in artifacts
- Check file permissions
- Verify browser installation

### Playwright installation issues

The pipeline includes `playwright install-deps` with error handling. If issues persist:
- Check GitLab runner has necessary permissions
- Review runner logs for specific errors

## Advanced Configuration

### Custom Timeout

Edit the automation script or use environment variables to adjust timeouts.

### Multiple Test Suites

Create separate config files for different test suites:
- `config.production.json`
- `config.staging.json`
- `config.development.json`

Then modify `.gitlab-ci.yml` to use different configs per branch/environment.

### Mobile Testing

Test your application in mobile viewports:

```bash
python3 automation.py --config config.json --browser=mobile --device="iPhone 13"
```

See [MOBILE_VIEW.md](MOBILE_VIEW.md) for more details.

## Requirements

- Python 3.7+
- Playwright browsers (installed automatically in CI)
- GitLab CI/CD with runners available

## Project Structure

```
.
├── automation.py          # Main automation script
├── models.py              # Data models
├── config.py              # Configuration loading
├── browser.py             # Browser management
├── runner.py              # Test runner
├── step_executor.py       # Step execution logic
├── reporter.py            # Report generation
├── utils.py               # Utility functions
├── config.json           # Test configuration (create from example)
├── config.example.json   # Example configuration
├── .gitlab-ci.yml        # GitLab CI/CD pipeline
├── requirements.txt      # Python dependencies
├── reports/              # Generated reports (gitignored)
├── LICENSE               # MIT License
├── CONTRIBUTING.md       # Contribution guidelines
└── README.md            # This file
```

## Documentation

- [INSTALL.md](INSTALL.md) - Installation guide and troubleshooting
- [GITLAB_CI_EXPLAINED.md](GITLAB_CI_EXPLAINED.md) - How GitLab CI/CD works
- [VISIBLE_MODE.md](VISIBLE_MODE.md) - Running in visible mode for debugging
- [MOBILE_VIEW.md](MOBILE_VIEW.md) - Mobile viewport testing
- [CODE_STRUCTURE.md](CODE_STRUCTURE.md) - Code architecture overview
- [GITLAB_PIPELINE_GUIDE.md](GITLAB_PIPELINE_GUIDE.md) - Pipeline usage guide
- [PIPELINE_INPUTS.md](PIPELINE_INPUTS.md) - Pipeline variables and inputs
- [DEPENDENCY_CHECKS.md](DEPENDENCY_CHECKS.md) - Dependency installation details
- [HOW_TO_RUN_PIPELINE.md](HOW_TO_RUN_PIPELINE.md) - Quick start guide

## Open Source

This project is open source and available under the MIT License. See [LICENSE](LICENSE) for details.

### Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on how to contribute.

### License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

For issues, questions, or contributions:
- Open an issue on GitLab
- Check the documentation files in the repository
- Review [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines

---

**Made with ❤️ for the open source community**
