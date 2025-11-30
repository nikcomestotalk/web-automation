# Running Automation in Visible Mode

You can watch the automation happen live by running in **visible mode** (non-headless). This is great for debugging and seeing what's happening step by step.

## Quick Start

### Option 1: Using Command Line Flag

```bash
# Run with visible browser window
python3 automation.py --config config.json --visible
```

Or using the short alias:
```bash
python3 automation.py --config config.json --headed
```

### Option 2: Using the Run Script

```bash
# Run with visible browser window
./run.sh --visible
```

Or:
```bash
./run.sh --headed
```

### Option 3: Using Environment Variable

```bash
# Set environment variable
export AUTOMATION_VISIBLE=true
python3 automation.py --config config.json
```

Or in one line:
```bash
AUTOMATION_VISIBLE=true python3 automation.py --config config.json
```

## What You'll See

When running in visible mode:
- ✅ Browser window opens and stays visible
- ✅ You can watch each step execute
- ✅ Actions happen with a slight delay (slow_mo) so you can follow along
- ✅ Browser stays open until the test completes
- ✅ Useful for debugging selector issues

## Example Usage

```bash
# Headless mode (default - faster, no window)
python3 automation.py --config config.json

# Visible mode (see what's happening)
python3 automation.py --config config.json --visible
```

## For GitLab CI/CD

In GitLab CI/CD, the browser always runs in headless mode (no display available). The `--visible` flag is ignored in CI environments and won't cause errors.

## Tips

1. **Debugging selectors**: Use visible mode to see if elements are being found correctly
2. **Verifying steps**: Watch each step execute to understand the flow
3. **Screenshot timing**: Take screenshots at any point if needed
4. **Interactive debugging**: You can manually inspect the page while it's open

## Options Summary

| Option | Description |
|--------|-------------|
| `--visible` or `--headed` | Run browser in visible mode |
| `--headless` | Explicitly run in headless mode (default) |
| `AUTOMATION_VISIBLE=true` | Environment variable for visible mode |

The visible mode adds a 500ms delay between actions so you can see what's happening. This can be helpful when debugging!

