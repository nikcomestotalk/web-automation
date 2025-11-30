# Dependency Checks and Deployment

This document explains all the dependency checks and deployments that happen automatically when the GitLab CI/CD pipeline runs.

## 🔄 Automatic Dependency Installation

When you trigger the pipeline (manually or automatically), GitLab runner automatically:

### 1. Python Environment Setup

✅ **Python Version Verification**
- Checks Python 3.11 is available
- Displays Python version in logs

✅ **Pip and Build Tools**
- Upgrades `pip` to latest version
- Installs/upgrades `setuptools` and `wheel`
- Ensures proper build environment

### 2. Python Package Installation

✅ **Install from requirements.txt**
- Installs `playwright>=1.40.0` and all its dependencies
- Falls back to `--no-build-isolation` if standard install fails
- Caches packages for faster subsequent runs

✅ **Verify Python Modules**
- Checks `playwright` module can be imported
- Verifies `asyncio` is available
- Confirms `json` module is accessible
- Fails pipeline if any critical module is missing

### 3. Playwright Browser Installation

✅ **Install Chromium Browser**
- Downloads and installs Chromium browser binary
- Fails pipeline if installation fails

✅ **Install System Dependencies**
- Installs required system libraries for Chromium
- Continues with warning if some dependencies fail (may still work)

✅ **Verify Browser Access**
- Confirms Playwright can access Chromium
- Verifies async API is functional
- Fails pipeline if browser is not accessible

### 4. File and Configuration Checks

✅ **Required Files**
- Checks `config.json` exists (fails if missing)
- Verifies all Python modules are present:
  - `automation.py`
  - `models.py`
  - `config.py`
  - `browser.py`
  - `runner.py`
  - `step_executor.py`
  - `reporter.py`
  - `utils.py`

✅ **Configuration Validation**
- Validates `config.json` contains valid JSON
- Checks if `cookies.txt` is referenced and exists
- Creates output directories (`reports/`, `reports/screenshots/`, `reports/videos/`)

## 📋 Complete Dependency List

### Runtime Dependencies
- **Python 3.11** - Runtime environment
- **Playwright** - Browser automation framework
- **asyncio** - Asynchronous operations (built-in)
- **json** - JSON parsing (built-in)

### System Dependencies (installed via `playwright install-deps`)
- Browser libraries (libnss3, libnspr4, etc.)
- Font libraries
- Graphics libraries
- Audio libraries

### Required Files
- `config.json` - Test configuration (required)
- `cookies.txt` - Cookie file (optional, if referenced in config)
- All Python modules listed above

## 🚨 Error Handling

The pipeline will **fail fast** if:
- ❌ Python is not available
- ❌ Playwright cannot be installed
- ❌ Chromium browser installation fails
- ❌ `config.json` is missing
- ❌ Required Python modules are missing
- ❌ `config.json` contains invalid JSON
- ❌ Playwright cannot access Chromium

The pipeline will **continue with warnings** if:
- ⚠️ Some system dependencies fail to install (may still work)
- ⚠️ `cookies.txt` is referenced but not found (tests may fail later)

## 🔍 Verification Steps

Each dependency is verified after installation:

1. **Python Packages**: Import test confirms installation
2. **Playwright**: Version check + API import test
3. **Chromium**: Executable path verification + async API test
4. **Files**: Existence checks before running tests
5. **Config**: JSON syntax validation

## 💾 Caching

The pipeline uses caching to speed up subsequent runs:
- **pip cache**: Python packages are cached (`.cache/pip`)
- **Playwright cache**: Browser binaries are cached (`.cache/playwright`)

Cached items persist between pipeline runs, so re-installation is faster.

## 📊 Log Output

During pipeline execution, you'll see detailed logs:

```
🐍 Checking Python version...
Python 3.11.x

📦 Installing/upgrading pip, setuptools, and wheel...
✅ Success

📥 Installing Python dependencies...
✅ Playwright installed

✅ Verifying Python dependencies...
✅ Playwright module imported successfully
✅ asyncio available
✅ json module available

🌐 Installing Playwright Chromium browser...
✅ Chromium installed

🔧 Installing Playwright system dependencies...
✅ System dependencies installed

✅ Verifying Playwright installation...
✅ Playwright async API available

📋 Checking required files...
✅ config.json found
✅ All required Python modules found

📁 Creating output directory...
✅ Output directory created: reports

🔎 Validating config.json syntax...
✅ config.json is valid JSON
✅ cookies.txt found
```

## 🔧 Troubleshooting

### "Playwright not installed correctly"
- Check `requirements.txt` exists and contains `playwright>=1.40.0`
- Review pip installation logs for specific errors
- Try clearing cache and re-running pipeline

### "Chromium browser not accessible"
- Check GitLab runner has sufficient disk space
- Verify network connectivity for downloading browser
- Review `playwright install-deps` output for missing system libraries

### "config.json not found"
- Ensure `config.json` is committed to repository
- Check file path is correct (should be in root directory)
- Verify file is not in `.gitignore`

### "Required module X not found"
- Ensure all Python files are committed to repository
- Check for typos in module names
- Verify file structure matches expected layout

## ✅ Success Criteria

The pipeline is ready to run tests when:
1. ✅ All Python packages are installed
2. ✅ Playwright browser is installed and accessible
3. ✅ All required files are present
4. ✅ Configuration is valid
5. ✅ Output directories are created

---

**Note**: All dependency checks happen automatically. You don't need to install anything manually - just trigger the pipeline and everything is handled!

