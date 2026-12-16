"""The light vector-only path must give the same pixels as the full stage."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cut
from paper import Paper
import master
from clockwork import FPS,T
if __name__=='__main__':
    for i in range(1,len(master.CUTS)):
        if master.uses_editor_only(i):
            assert all(not cut.threed(f/(FPS*T)) for f in range(*master.bounds(i)))
    p=Paper(736)
    g=cut.Studio(736,0)
    for f in [163,226,470,553,1193,1390]:
        assert cut.photo(p,f/FPS,2)==cut.photo(g,f/FPS,2),f
    print('The vector-only stage matches all six test positions.')

