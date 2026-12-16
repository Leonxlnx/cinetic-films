"""A quick score swap, followed by the finished review copy."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import *
if __name__=='__main__':
    m=Mix(LENGTH,0.);m.studio();m.valley();m.gather()
    m.bake(S/'rift-a-quiet.mp4',S/'rift-c.mp4')
    print('Ready to screen 640',flush=True)
    from edition import main
    main('rift-d',960,1,0,2592)
