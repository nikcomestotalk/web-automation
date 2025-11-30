# Installation Guide

## Local Development Setup

If you're using Python 3.14 or encountering build errors, use a virtual environment:

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

Or use the provided setup script:

```bash
./setup.sh
```

## Troubleshooting Installation Issues

### Error: "externally-managed-environment"

Your system Python is protected. Use a virtual environment (see above).

### Error: Building wheel for greenlet failed

This usually happens with Python 3.14 or newer. Solutions:

1. **Use Python 3.11 or 3.12** (recommended):
   ```bash
   # Install Python 3.12 via Homebrew
   brew install python@3.12
   python3.12 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Install build dependencies**:
   ```bash
   # macOS
   xcode-select --install
   brew install pkg-config
   
   # Then try again
   pip install -r requirements.txt
   ```

3. **Use pre-built wheels**:
   ```bash
   pip install --only-binary=all playwright
   ```

### GitLab CI/CD

The GitLab CI configuration handles dependencies automatically. If you encounter issues:

- Check the GitLab runner's Python version (should be 3.8-3.12)
- Review the pipeline logs for specific error messages
- The CI configuration includes fallback installation methods

## Verification

Test your installation:

```bash
python3 automation.py --url https://example.com --name "Test"
```

If this works, you're all set! 🎉

