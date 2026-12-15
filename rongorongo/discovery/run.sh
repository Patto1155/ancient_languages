#!/usr/bin/env bash
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$DIR/../.." && pwd)"

cd "$ROOT"
python3 rongorongo/discovery/core_vs_tail.py
python3 rongorongo/discovery/segmentation_and_particles.py
python3 rongorongo/discovery/adjudicate_disputes.py
python3 rongorongo/discovery/build_results.py
