"""Grouped readability, seam and contact proofs for the last editorial pass."""
from pathlib import Path
import sys,subprocess as sp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from paths import ROOT
def run(file,*args):
    sp.run([sys.executable,str(ROOT/'tests'/file),*args],check=True)
if __name__=='__main__':
    run('joins.py','-w','1920','-q','1','-n','6','--name','nativejoins','-b','18.64','24','36','40.06','46.86','52','92')
    run('passages.py','--dir','native3b','choice','numeral','touch','wipe','springbase','strike','keys','inside')

