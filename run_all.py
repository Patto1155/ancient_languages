#!/usr/bin/env python3
"""Reproduce the initial investigation from included snapshots, offline."""
from pathlib import Path
import subprocess, sys
root=Path(__file__).resolve().parent
steps=['rongorongo/experiment.py','rongorongo/audit.py',
       'rongorongo/generalization/experiment.py','rongorongo/generalization/component_exploration.py',
       'linear_a/experiment.py','linear_a/posthoc_quantity_audit.py','linear_a/wi_followup.py',
       'linear_a/fractions/experiment.py','linear_a/fractions/representation_sensitivity.py',
       'linear_a/fractions/grand_totals.py','sigla_access/decode_sigla.py',
       'lead_verify.py','lead_followup_verify.py','lead_evidence_audit.py']
logs=root/'rerun_logs'; logs.mkdir(exist_ok=True)
for step in steps:
    print('Running',step,flush=True)
    r=subprocess.run([sys.executable,str(root/step)],cwd=root,capture_output=True,text=True)
    (logs/(step.replace('/','_')+'.log')).write_text(r.stdout+r.stderr)
    if r.returncode:raise SystemExit(f'{step} failed; see rerun_logs')
print('All experiments and independent checks completed. Read the reports for limits.')
