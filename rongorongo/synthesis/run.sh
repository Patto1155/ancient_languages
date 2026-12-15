#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=rongorongo/synthesis
if [[ ! -f rongorongo/atlas/local/atlas.sqlite ]]; then
    echo "Build the local atlas first. See rongorongo/atlas/README.md." >&2
    exit 1
fi
export PYTHONHASHSEED=0
python3 "$d/echo/study.py" > "$d/echo/results.txt"
for script in align audit paths residual staff short; do
    python3 "$d/joins/$script.py" > "$d/joins/$script.txt"
done
python3 "$d/combined/run.py" > "$d/combined/results.txt"
cd "$d"
sha256sum -c evidence.sha256
