# How to Run GitLab Pipeline - Quick Guide

## 🎯 Simple Answer

**No inputs needed!** Just click "Run pipeline" and it works.

## 📸 Step-by-Step (with screenshots description)

### Step 1: Go to Pipelines
1. Open your GitLab project
2. Click **CI/CD** in the left sidebar
3. Click **Pipelines**

### Step 2: Click "Run pipeline"
- You'll see a blue button **"Run pipeline"** in the top right
- Click it!

### Step 3: Select Branch
- A dialog opens
- **Select branch**: Choose `main` (or `master`, or any branch)
- Leave **Variables** section empty (you don't need to add anything!)

### Step 4: Click "Run pipeline" Again
- Click the blue **"Run pipeline"** button at the bottom
- Done! ✅

## 🎬 What Happens Next

1. ✅ Pipeline starts running automatically
2. ✅ All dependencies are installed automatically
3. ✅ Tests run from `config.json`
4. ✅ Report is generated
5. ✅ You can view results in artifacts

## ❓ Do I Need to Pass Any Variables?

**NO!** Just run the pipeline as-is.

### Optional: If You Want to Customize

You can optionally add variables (but you don't need to):

| Variable | What It Does | Example |
|----------|-------------|---------|
| `OUTPUT_DIR` | Change report folder name | `my-reports` |

**To add a variable** (optional):
1. In the "Run pipeline" dialog
2. Click **"Add variable"**
3. Enter:
   - **Key**: `OUTPUT_DIR`
   - **Value**: `my-reports`
4. Click **"Run pipeline"**

But again, **this is optional** - the default works perfectly!

## 🔄 Automatic Triggers

The pipeline also runs automatically on:
- ✅ Push to `main`/`master` branch
- ✅ Creating/updating merge requests
- ✅ Scheduled runs (if configured)

## 📊 View Results

After pipeline completes:

1. Click on the pipeline run
2. Click on the **automation** job
3. Scroll to **"Job artifacts"**
4. Click **"Browse"**
5. Open `reports/report.html`

## ✅ Summary

**What you need to do:**
1. Go to CI/CD → Pipelines
2. Click "Run pipeline"
3. Select branch
4. Click "Run pipeline" again

**What you DON'T need:**
- ❌ No variables to add
- ❌ No inputs to provide
- ❌ No configuration changes

**That's it!** 🚀

---

**Need more details?** See [PIPELINE_INPUTS.md](PIPELINE_INPUTS.md)

