#!/usr/bin/env bash
# Unit tests (with a 100% coverage gate when coverage.py and PyYAML are installed), then the end-to-end install test.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"; cd "$root"
if python3 -c "import coverage, yaml" 2>/dev/null; then
  python3 -m coverage run -m unittest discover -s tests
  python3 -m coverage report --fail-under=100
else
  echo "coverage.py or PyYAML not installed (pip install coverage pyyaml): running tests without the coverage gate"
  python3 -m unittest discover -s tests
fi
bash scripts/test-install.sh
