"""Look at the five different fi trajectories above the actual plate."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent/"earlier" if (EX.parent/"earlier"/"FROZEN.json").exists() else EX.parent
sys.path.insert(0,str(EX.parent.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
sys.path.insert(0,str(EX))

from stills import sheet,pose
from transfer import TURNS

if __name__=="__main__":
    for key in TURNS:
        sheet("row-"+key,pose(key,range(1653,1673),4),405,0,395)
    sheet("compare-turns",[[(key,k) for k in (1659,1662,1665,1668)] for key in TURNS],381,0,596)
