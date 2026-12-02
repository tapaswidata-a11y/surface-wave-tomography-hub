#!/usr/bin/env bash
set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${SCRIPT_DIR}"

MSG="${1:-Update tomography results and figures}"

echo "1) Syncing latest figures and CSV tables..."
python3 sync_results.py

echo "2) Committing and pushing to GitHub Pages..."
git add -A
if git diff --cached --quiet; then
  echo "No changes to commit."
else
  git commit -m "${MSG}"
  git push origin main
  echo "Published! GitHub Pages will update within ~1 minute."
fi
