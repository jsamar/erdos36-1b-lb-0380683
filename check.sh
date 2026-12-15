#!/usr/bin/env bash
set -euo pipefail

echo "=== 1. Verifying SHA-256 manifest ==="
sha256sum -c SHA256SUMS

echo "=== 2. Verifying exact global grid & partition at 0.380683 (zero floats) ==="
python3 -I verify_global685.py .380683 global_main685_grid.json global_main685_remaining.json whole_coverage_receipt.json uncovered.json guard_rows.json

echo "=== 3. Replaying every required row, preliminary branch & odd-part budget from raw integers ==="
python3 -I replay_required_rows.py .380683

echo "=== ALL CHECKS PASSED: C_1b > 0.380683 ==="
