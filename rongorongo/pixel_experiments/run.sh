set -eu
D="$(cd "$(dirname "$0")" && pwd)"
cd "$D/../.."
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=$D/lib PATH=$(dirname $(uv python find 3.13)):$PATH
python3 $D/model.py >$D/model.log
python3 $D/transfer.py >$D/transfer.log
