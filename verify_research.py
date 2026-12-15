"""Rebuild the deterministic offline checks and verify the saved evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(script, *args):
    print("Checking", script, *args, flush=True)
    return subprocess.run([sys.executable, script, *args], cwd=ROOT, check=True,
                          stdout=subprocess.PIPE).stdout


def main():
    expected = {}
    for line in (ROOT / 'generated.sha256').read_text().splitlines():
        digest, path = line.split()
        expected[path] = digest

    run('rongorongo/atlas/check_registry.py')
    run('rongorongo/rapanui/check_lexicon.py')
    leads = json.loads(run('followup/lead_checks.py'))
    assert leads['changed_clear_occurrences'] == 11
    assert {r['line'] for r in leads['suffix_scan']} == {'Ra5', 'Ev6', 'Hv12', 'Bv12', 'Gr2', 'Kr3'}
    assert len(leads['prefix_scan']) == 7
    run('rongorongo/mamari/compare.py')
    run('lead_evidence_audit.py')
    run('linear_a/restoration/experiment.py')
    run('followup/check.py')
    run('followup/dot_order.py')
    for path, digest in expected.items():
        if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise SystemExit(f'Generated evidence changed: {path}')

    for flags, name in [((), 'results'), (('--za',), 'reserve')]:
        actual = json.loads(run('followup/morphology/test_position.py', *flags))
        if actual != json.loads((ROOT / f'followup/morphology/{name}.json').read_text()):
            raise SystemExit(f'Morphology {name} changed')

    run('followup/grammar/position.py')
    run('followup/grammar/position.py', '--reserve')
    run('followup/adjudicate.py')
    subprocess.run(['git', 'diff', '--exit-code', '--stat', '--', 'followup',
                    'evidence_results', 'linear_a/restoration'], cwd=ROOT, check=True)
    print('Offline research checks passed.')


if __name__ == '__main__':
    main()
