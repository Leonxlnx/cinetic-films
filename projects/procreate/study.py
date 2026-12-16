"""Local study only. Uses the shared read-only time references."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
sys.path.insert(0,str(D.parents[1]/'work/nine'))
import detail
for k,windows in [('1', [(183,209,1),(914,958,3),(1586,1598,1),(2788,2875,4)]),('7',[(65,86,1),(142,159,1),(340,355,1),(710,756,3)]),('9',[(125,139,1),(244,260,1),(278,292,1),(560,582,1)])]:
    guard.budget(D,10)
    detail.sheet(k,windows,width=180,cols=6,target=D/'refs'/('v-'+k+'.jpg'))
    detail.inspect(k,windows)

