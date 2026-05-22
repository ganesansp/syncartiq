#!/usr/bin/env bash
# Run Selenium test suite and open the HTML report.
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

export HEADLESS="${HEADLESS:-true}"
export FRONTEND_URL="${FRONTEND_URL:-http://localhost:3000}"
export TEST_EMAIL="${TEST_EMAIL:-srameshdking@gmail.com}"
export TEST_PASSWORD="${TEST_PASSWORD:-Secret123!}"

echo "==================================="
echo "  SyncArtiq Selenium Test Suite"
echo "==================================="
echo "Frontend : $FRONTEND_URL"
echo "Headless : $HEADLESS"
echo "Email    : $TEST_EMAIL"
echo "-----------------------------------"

mkdir -p reports screenshots

python3 -m pytest "$@" \
    --html=reports/test_report.html \
    --self-contained-html \
    -v

echo ""
echo "Report saved to: $SCRIPT_DIR/reports/test_report.html"
