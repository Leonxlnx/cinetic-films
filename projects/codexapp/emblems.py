from base import *
from PIL import Image,ImageDraw
import numpy as np
def spans(mask):
    rid=np.flatnonzero(mask)
    return [(g[0],g[-1])for g in np.split(rid,np.flatnonzero(np.diff(rid)>2)+1)]if len(rid)else []
def analyse(name):
    p=RAW/(name+'-opengraph.png')
    im=Image.open(p).convert('RGB')
    w,h=im.size
    x=np.array(im)
    lines=[str(p.name)+' '+str(im.size)]
    for k in range(0,h,max(1,h//22)):
        row=x[k].astype('i2')
        zones=spans(np.max(abs(np.diff(row,axis=0)),axis=1)>13)
        lines.append('%4d '%k+' '.join('%02x%02x%02x'%tuple(q)for q in row[::max(1,w//8)])+' | '+' '.join(str(a)+'-'+str(b)for a,b in zones[:10]))
    (SEE/(name+'-scan.txt')).write_text('\n'.join(lines))
    im.thumbnail((980,600),Image.Resampling.LANCZOS)
    im.save(V/(name+'-scan.png'))
if __name__=='__main__':
    for name in ('launch','product'):analyse(name)
