# GitLab Pipeline Inputs and Variables

This document explains what inputs and variables you need to provide (or can optionally provide) when running the GitLab pipeline.

## 🎯 Quick Answer

**No pipeline inputs are required!** The pipeline runs automatically with default settings.

## ✅ Required Files (No Inputs Needed)

The pipeline automatically uses these files from your repository:
- ✅ `config.json` - Your test configuration (must exist in repository)
- ✅ `cookies.txt` - Cookie file (optional, only if referenced in config.json)
- ✅ All Python modules (`automation.py`, `models.py`, etc.)

## 📋 Optional Pipeline Variables

You can optionally override defaults using GitLab CI/CD variables:

### Setting Variables in GitLab

1. Go to your project → **Settings** → **CI/CD**
2. Expand **Variables** section
3. Click **Add variable**
4. Set Key and Value
5. Click **Add variable**

### Available Variables

| Variable | Default | Description | Required |
|----------|---------|-------------|----------|
| `OUTPUT_DIR` | `reports` | Directory where reports, screenshots, and videos are saved | ❌ No |
| `AUTOMATION_CONFIG` | `config.json` | Path to configuration file | ❌ No |

### Example: Custom Output Directory

To save reports to a different directory:

1. In GitLab: **Settings** → **CI/CD** → **Variables**
2. Add variable:
   - **Key**: `OUTPUT_DIR`
   - **Value**: `my-custom-reports`
   - **Type**: Variable
   - Click **Add variable**

3. The pipeline will now save reports to `my-custom-reports/`

### Example: Custom Config File

To use a different config file:

1. In GitLab: **Settings** → **CI/CD** → **Variables**
2. Add variable:
   - **Key**: `AUTOMATION_CONFIG`
   - **Value**: `config.production.json`
   - **Type**: Variable
   - Click **Add variable**

3. Update `.gitlab-ci.yml` to use the variable (see below)

## 🔧 Advanced: Using Environment Variables for Tests

Instead of using `config.json`, you can set tests via environment variables (advanced use case):

### Option 1: Single URL Test

Set these variables in GitLab CI/CD:

- **`AUTOMATION_URL`**: `https://example.com`
- **`AUTOMATION_NAME`**: `My Test Name`

### Option 2: JSON Format

Set this variable in GitLab CI/CD:

- **`AUTOMATION_TESTS`**: 
  ```json
  {
    "tests": [
      {
        "name": "Test Name",
        "url": "https://example.com",
        "checks": [
          {
            "name": "Check description",
            "type": "exists",
            "selector": "body"
          }
        ]
      }
    ]
  }
  ```

**Note**: Using environment variables is not recommended. Use `config.json` instead for better maintainability.

## 🚀 Manual Pipeline Trigger

When manually triggering the pipeline:

### Via GitLab UI

1. Go to **CI/CD** → **Pipelines**
2. Click **Run pipeline**
3. **Select branch** (usually `main` or `master`)
4. **Optionally add variables**:
   - Click **"Add variable"**
   - Add any of the optional variables above
5. Click **Run pipeline**

**You don't need to add any variables** - just click "Run pipeline" and it will work!

### Via GitLab API

```bash
curl --request POST \
  --header "PRIVATE-TOKEN: <your-token>" \
  --form "variables[OUTPUT_DIR]=custom-reports" \
  "https://gitlab.com/api/v4/projects/<project-id>/pipeline?ref=main"
```

## 📝 Current Pipeline Configuration

The pipeline currently runs with these settings:

```yaml
variables:
  OUTPUT_DIR: "reports"  # Can be overridden via GitLab CI/CD variable

script:
  - python3 automation.py --config config.json --output ${OUTPUT_DIR}
```

This means:
- ✅ Uses `config.json` from repository root
- ✅ Saves reports to `reports/` directory
- ✅ No inputs required

## 🔄 Modifying Pipeline to Use Variables

If you want to make the pipeline use `AUTOMATION_CONFIG` variable:

Update `.gitlab-ci.yml` script section:

```yaml
script:
  - python3 automation.py --config ${AUTOMATION_CONFIG:-config.json} --output ${OUTPUT_DIR}
```

The `${AUTOMATION_CONFIG:-config.json}` syntax means:
- Use `AUTOMATION_CONFIG` variable if set
- Otherwise, default to `config.json`

## 📊 Summary

### What You Need to Do

✅ **Nothing!** Just:
1. Ensure `config.json` exists in your repository
2. Trigger the pipeline (manually or automatically)
3. Pipeline runs with default settings

### Optional Enhancements

If you want more control:
- Set `OUTPUT_DIR` variable to change report location
- Set `AUTOMATION_CONFIG` variable to use different config file (requires code change)
- Use environment variables for test configuration (not recommended)

## ❓ Frequently Asked Questions

**Q: Do I need to pass any inputs when running the pipeline?**  
A: No! Everything is configured via files in the repository.

**Q: Can I override the config file?**  
A: Currently, it's hardcoded to `config.json`. You can modify `.gitlab-ci.yml` to support a variable (see above).

**Q: Can I change the output directory?**  
A: Yes! Set the `OUTPUT_DIR` CI/CD variable in GitLab settings.

**Q: What if I want to run different tests per branch?**  
A: Create different config files (`config.staging.json`, `config.production.json`) and modify `.gitlab-ci.yml` to select based on branch.

**Q: Do I need to set up any secrets or tokens?**  
A: No! The automation doesn't require any external authentication unless your tests access protected resources.

---

**TL;DR**: No inputs needed! Just push `config.json` and run the pipeline. Everything else is automatic. 🚀

