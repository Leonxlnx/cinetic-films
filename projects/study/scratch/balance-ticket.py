"""Listen through the revised inscription, then check every AAC marker."""
from pathlib import Path
import subprocess as sp
import sys
ROOT=Path(__file__).resolve().parents[1]
def run(*a):return sp.run([sys.executable,*map(str,a)]).returncode
code=run(ROOT/'mix_parts.py','theorem-f')
code+=run(ROOT/'contacts.py','theorem-f','--out',ROOT/'scratch/theorem-f-proof/audio-band')
code+=run(ROOT/'scratch'/'translation.py','--all')
sys.exit(code)
