#!/usr/bin/env python3
"""Builds the five figures of the paper into out/ (svg and png).

Fig. 5 reads data_eval/*.json; these are refreshed here from ../out (run `python py/main.py` first).
Run (Windows cmd, one line, from the repository root):
  pip install resvg_py pillow rdflib && python py\\main.py && cd figures && python build_all.py
"""
import shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in ("retention.json", "hub_pair.json"):
    shutil.copyfile(HERE.parent / "out" / name, HERE / "data_eval" / name)
for script in ("fig_pattern", "fig_case_stone", "fig_dingle_map", "fig_dingle_proxies", "fig_eval"):
    print("==", script)
    subprocess.run([sys.executable, str(HERE / f"{script}.py")], check=True, cwd=HERE)
