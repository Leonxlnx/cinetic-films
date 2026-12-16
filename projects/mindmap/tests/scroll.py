"""Consider how long to hold the incoming prompt while the answer arrives.

A is the release candidate with the standard scroll, B the moving camera,
C a compressed toolbar and D a brief pause inside the actual chat body.
Each column uses the same text and metrics as the release.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from reply import *
def stage(mode,b):
    if mode==0:return 0.,SCROLL*ease(b,36.983,38.076),1.
    x=ease(b,37.061,38.022)
    y=ease(b,38.932,40.078)
    if mode==1:
        # Keep the header and the full question. Actions below frame.
        return 0.,50.*x,1.
    if mode==2:
        # Two distinct notes. 2.9s for the prompt, then 2.6s for the reply.
        y=ease(b,39.246,40.172)
        return 0.,50.*x+(SCROLL-50.)*y,1.
    if mode==3:
        # Leave the bottom of the prompt behind only as the answer breaks out.
        y=ease(b,40.311,41.482)
        return 0.,50.*x+(SCROLL-50.)*y,1.
def render(mode,b):
    pan,s,z=stage(mode,b)
    p,c=ui.page(1920,1080,.4,0xC5F1DF)
    c.translate(960.,pan)
    c.scale(z,z);c.translate(-960.,0.)
    g.rr(c,90,50,1740,2100,55,0xFFFFFF)
    maincap(c,'Chat',157,142,75,0x1C1C1F,533)
    g.line(c,90,234,1830,234,3.8,ui.rule)
    c.save();g.box(c,90.,236.,1740.,1660.)
    c.translate(0.,-s)
    g.rr(c,250.,307.,1504.,430.,55,0xEEF0F8)
    g.rr(c,1600.,604.,154.,133.,0,0xEEF0F8)
    draft(c)
    if b<37.2:
        for i in range(3):g.disk(c,216+54*i,879,17,0xDAE1E3)
    else:
        answer(c)
        r=soft(b,37.187,37.986)
        g.rr(c,90.,792.+r*580.,1740.,840.,0.,0xFFFFFF)
    c.restore()
    im=ui.result(p)[:,:,:3][:,:,::-1]
    return cv.resize(im,(354,199),interpolation=cv.INTER_AREA)
if __name__=='__main__':
    data=np.vstack([np.hstack([render(i,b) for i in range(4)]) for b in (36.8,37.58,38.15,39.52,40.32,40.97)])
    cv.imwrite(str(F/'scroll2.png'),data)
