#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

python3 sequence.py
python3 visual.py
python3 combine.py > results.txt
python3 aspect.py > aspect.txt
python3 controls.py > controls.txt
python3 crop.py > crop.txt
python3 matched.py > matched.txt
python3 shuffle.py > shuffle.txt
