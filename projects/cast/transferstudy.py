"""Small optical comparison boards, no video output."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import envelope,plates
from proofplates import compact


def stamp(c,t,variant):
    plates.paper(c,t,"A","C",variant)


def states(which):
    if which in ("all","letter"):
        compact("registered",["register","frost","ivory"],[398,401,403,405,408,411,413,416],
                envelope.demo,(0,0,1920,1080),230,focus=[405,411])
    if which in ("all","plate"):
        compact("tracked",["flat","roll","bind","half"],[1616,1619,1621,1623,1625,1628],
                stamp,(117,81,1803,460),310,focus=[1621])
        compact("press-color",["bind"],[1651,1659,1662,1665,1669,1676],
                stamp,(452,395,1468,722),282,focus=[1665])


if __name__=="__main__":
    states(sys.argv[1] if len(sys.argv)>1 else "all")
