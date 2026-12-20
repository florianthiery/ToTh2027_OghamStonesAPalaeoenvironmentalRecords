#!/usr/bin/env python3
"""Single entry point: reruns every check behind the numbers in the ToTh 2027 paper.

    python py/main.py            # all checks
    python py/main.py retention  # one check

Inputs are read from data/ and shapes/, results are written to out/ (tracked, so a rerun
shows with `git status` whether anything changed). Every check is deterministic (seed 2027).
"""
import subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = {
    "retention": "measure_retention.py",         # Fig. 5A: classes that reach a CRM class
    "hub_pair": "hub_pair.py",                   # Fig. 5B: stones in the hub, window statements by type
    "doubt_loss": "doubt_loss.py",               # EpiDoc markers vs typed statements, type from weight alone
    "definition_coverage": "definition_coverage.py",  # classes with a written definition
    "gate_faults": "gate_faults_cases.py",       # seeded faults against the SHACL gates
}

def main():
    want = sys.argv[1:] or list(STEPS)
    for k in want:
        if k not in STEPS:
            sys.exit(f"unknown step {k}; choose from {', '.join(STEPS)}")
        print(f"== {k}")
        subprocess.run([sys.executable, str(HERE / STEPS[k])], check=True)

if __name__ == "__main__":
    main()
