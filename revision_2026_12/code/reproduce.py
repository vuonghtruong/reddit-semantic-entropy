"""Recreate the ten style revisions using the included saved plotting inputs."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
jobs=[
    ('render_profiles_and_checks.py', ['--root',str(ROOT)]),
    ('render_figures_3_to_6.py', ['--inputs',str(ROOT/'source_data'),'--output',str(ROOT/'Figures')]),
    ('render_s1.py', ['--inputs',str(ROOT/'source_data'),'--output',str(ROOT/'Figures')]),
]
for script,args in jobs:
    subprocess.run([sys.executable,str(ROOT/'code'/script),*args],check=True)
