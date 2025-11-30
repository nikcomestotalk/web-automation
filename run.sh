#!/bin/bash

# Script to run automation tests locally
# This is for local testing - GitLab CI/CD runs automatically in pipelines

echo "🚀 Running Web Automation Tests..."
echo ""
echo "Note: For GitLab CI/CD, tests run automatically in pipelines."
echo "This script is for local testing only."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment not found. Creating one..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
    echo ""
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies if requirements.txt exists
if [ -f "requirements.txt" ]; then
    echo "📦 Checking dependencies..."
    if ! python3 -c "import playwright" 2>/dev/null; then
        echo "Installing dependencies..."
        pip install --upgrade pip setuptools wheel -q
        pip install -r requirements.txt -q
        echo "✅ Dependencies installed"
    else
        echo "✅ Dependencies already installed"
    fi
    echo ""
fi

# Check if playwright browsers are installed
if ! playwright --version > /dev/null 2>&1; then
    echo "🌐 Installing Playwright browsers..."
    playwright install chromium
    echo "✅ Playwright browsers installed"
    echo ""
fi

# Run automation tests
echo "▶️  Starting automation tests..."
echo ""

# Check for visible mode flag
VISIBLE_MODE=""
if [ "$1" == "--visible" ] || [ "$1" == "--headed" ]; then
    VISIBLE_MODE="--visible"
    echo "👁️  Running in VISIBLE mode - you will see the browser window"
    echo ""
fi

# Check if config.json exists
if [ -f "config.json" ]; then
    python3 automation.py --config config.json $VISIBLE_MODE
else
    echo "⚠️  No config.json found. Creating example..."
    echo "Please edit config.json with your test URLs, then run this script again."
    echo ""
    exit 1
fi

echo ""
echo "📄 Report generated in reports/report.html"
echo "Open it with: open reports/report.html"

