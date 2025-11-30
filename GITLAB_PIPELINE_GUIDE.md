# GitLab Pipeline Guide - Running Automation Tests

This guide explains how anyone with access to the repository can run the automation tests through GitLab CI/CD.

## 🚀 Quick Start: Running the Pipeline

### Option 1: Manual Trigger (Recommended for Testing)

1. **Go to your GitLab project**
   - Navigate to your project in GitLab

2. **Open the Pipelines page**
   - Click on **CI/CD** in the left sidebar
   - Click on **Pipelines** (or go directly to `https://your-gitlab.com/your-group/your-project/-/pipelines`)

3. **Click "Run pipeline"**
   - You'll see a blue button **"Run pipeline"** in the top right
   - Click it!

4. **Select branch**
   - Choose the branch you want to test (usually `main` or `master`)
   - Click **"Run pipeline"** again

5. **Wait for results**
   - The pipeline will start running immediately
   - You can see the progress in real-time
   - It typically takes 2-5 minutes to complete

### Option 2: Automatic Trigger

The pipeline also runs automatically:
- ✅ On every push to `main` or `master` branch
- ✅ When creating/updating merge requests
- ✅ On scheduled intervals (if configured)
- ✅ Via API calls

## 📊 Viewing Results

### Step 1: Open the Pipeline
1. Go to **CI/CD** → **Pipelines**
2. Click on the pipeline run you want to check

### Step 2: Check Job Status
- **Green checkmark** ✅ = All tests passed
- **Red X** ❌ = One or more tests failed
- **Orange circle** 🟠 = Pipeline is still running

### Step 3: View the Report
1. Click on the **automation** job in the pipeline
2. Scroll down to **Job artifacts** section
3. Click **"Browse"** button
4. Navigate to `reports/` folder
5. Open `report.html` in your browser

The HTML report includes:
- 📊 Summary dashboard with pass/fail counts
- 📋 Detailed results for each test
- 🖼️ Screenshots from each test
- 🎥 Videos (if enabled) of test execution
- ⏱️ Timing information
- 🔗 Links to tested URLs

## ✅ Understanding Results

### Pipeline Status

- **✅ Passed**: All automation tests completed successfully
  - All steps executed correctly
  - All checks passed
  - No errors encountered

- **❌ Failed**: One or more tests failed
  - Check the job logs for error details
  - View the HTML report to see which specific test failed
  - Review screenshots to see the state when failure occurred

### Common Issues

1. **"Tests failed"**
   - Check the HTML report for specific failure details
   - Look at screenshots to see what the page looked like
   - Review error messages in the job logs

2. **"Pipeline canceled"**
   - Pipeline was manually stopped
   - GitLab runner ran out of resources
   - Timeout occurred (very rare)

3. **"Tests are stuck"**
   - Check if the website being tested is accessible
   - Review job logs for network timeouts
   - Contact the team if issue persists

## 🔧 Configuration

### Test Configuration

All tests are configured in `config.json`. To add or modify tests:
1. Edit `config.json` in your repository
2. Commit and push changes
3. Pipeline will automatically run with new configuration

### Pipeline Configuration

The pipeline is configured in `.gitlab-ci.yml`. Key settings:
- **Python version**: 3.11
- **Artifacts retention**: 30 days
- **Report location**: `reports/report.html`

## 📝 Permissions

**Who can run the pipeline:**
- ✅ Anyone with Developer role or higher
- ✅ Repository Maintainers
- ✅ Project Owners

**To check your access:**
1. Go to your project
2. Navigate to **Settings** → **Members**
3. Check your role next to your name

## 🆘 Need Help?

1. **Check the logs**: Click on the job → View full logs
2. **Review the report**: Download and open `reports/report.html`
3. **Contact the team**: If issues persist

## 💡 Tips

- **Run pipelines before deploying**: Catch issues early
- **Check reports regularly**: Monitor test trends over time
- **Use scheduled pipelines**: Set up daily/weekly runs for continuous monitoring
- **Review artifacts**: Screenshots and videos help debug issues quickly

---

**Happy Testing! 🎉**

