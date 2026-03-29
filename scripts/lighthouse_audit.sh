#!/bin/bash
# Runs Lighthouse performance and accessibility audit against the frontend
# Conforms to §3.11 requirement of maintaining Lighthouse > 90

echo "Starting Lighthouse audit on CloudOps Intelligence Dashboard..."

# Ensure directory exists
mkdir -p ../reports

# Run Lighthouse in headless Chrome
npx lighthouse http://localhost:5173 \
    --view \
    --output html \
    --output-path ../reports/lighthouse_report.html \
    --chrome-flags="--headless" \
    --only-categories=performance,accessibility,best-practices,seo

echo "Audit complete! Report generated at cloudops-intelligence/reports/lighthouse_report.html"
