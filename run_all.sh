#!/usr/bin/env bash
# Run both fog validation analyses against the sample data.
# Usage: ./run_all.sh [--ref-range N]
#
# Outputs land in:
#   outputs/raw/        — raw (non-normalised) plots + CSV
#   outputs/normalized/ — normalised plots + CSV

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COUNTS="$SCRIPT_DIR/data/counts.csv"
INTENSITY="$SCRIPT_DIR/data/intensity.csv"
REF_RANGE="${1:-15}"

echo "=========================================="
echo "Fog Validation — running both analyses"
echo "  counts   : $COUNTS"
echo "  intensity: $INTENSITY"
echo "  ref range: ${REF_RANGE}m"
echo "=========================================="
echo

python3 "$SCRIPT_DIR/raw_analysis.py" \
    --counts    "$COUNTS" \
    --intensity "$INTENSITY" \
    --output-dir "$SCRIPT_DIR/outputs/raw"

echo

python3 "$SCRIPT_DIR/normalized_analysis.py" \
    --counts    "$COUNTS" \
    --intensity "$INTENSITY" \
    --ref-range "$REF_RANGE" \
    --output-dir "$SCRIPT_DIR/outputs/normalized"

echo
echo "=========================================="
echo "All done.  Results in outputs/"
echo "=========================================="
