"""Small stills and geometric checks for both counts of the working program."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image
import numpy as np
import skia as sk
from xml.etree import ElementTree as ET
import paper,pleat


def proof(top=12,bottom=12,open_=0.,width=960,stem='print'):
    from unittest.mock import patch
    edge=paper.edge
    with patch.object(paper,'edge',lambda u,s,_:edge(u,s,open_)):
        raw=paper.print_svg(paper.fan(top),pleat.leaf,paper.fan(bottom),pleat.iris)
    ET.fromstring(raw)
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw.encode('utf8')))
    surf=sk.Surface(width,width*9//16)
    c=surf.getCanvas()
    c.scale(width/1920,width/1920)
    svg.render(c)
    dest=ROOT/'frames'/(f'{stem}-{top}-{bottom}-{round(100*open_)}.png')
    Image.fromarray(surf.makeImageSnapshot().toarray()[:,:,[2,1,0]]).save(dest)
    return dest


def jacobian():
    x=np.linspace(0,1,101)[:,None]
    w=np.c_[(1-x)**3,3*x*(1-x)**2,3*x*x*(1-x),x*x*x]
    low=float('inf')
    for s in (-1,1):
        for v in np.linspace(0,1,13):
            a=np.stack([w@paper.edge(u,s,v) for u in x[:,0]])
            h,q=np.gradient(a,axis=(0,1))
            cross=(h[:,:,0]*q[:,:,1]-q[:,:,0]*h[:,:,1])*s
            low=min(low,cross.min())
    return low


if __name__=='__main__':
    print("minimum orientation",jacobian())
    for i,(a,b,opening) in enumerate([(6,6,0),(12,6,0),(12,12,0),(12,12,.5),(12,12,1)]):
        budget(ROOT)
        print(proof(a,b,opening))
