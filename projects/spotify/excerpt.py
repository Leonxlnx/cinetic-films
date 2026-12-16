"""Make two matched ten-second proofs, both using the same real score edit."""
from render import *
import listening

def testversions(tags=(0,1)):
    listening.output('mix-preview',quick=True)
    for i in tags:
        out=H/'review'/f'handoff-{i}.mp4'
        render('splice',out,Budget(960,'proof',i),1470,2070,H/'review/mix-preview.wav')
        print(listening.compare(out,1470),flush=True)

if __name__=='__main__':testversions()
