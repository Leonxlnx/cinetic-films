"""Local geometry checks for the word masks."""
from machine import *
import return_to_subject as r
import opening as o
from return_fit import offsets
from frame import *
def contact():
    for f in range(2061,2076):
        n=r.signal(f)
        path=r.aperture(f)
        x0=n.x-.5*width(r.WATCH,n.size,r.WATCH_WT,n.ls)
        w=n.x*2.-2*x0
        count=sum(path.contains(x0+w*j/40,n.y+n.size*k/8) for j in range(41) for k in range(-3,4))
        print(f,'%.1f%%'%(count/2.87))
def overlap():
    print('handoff first and second clause',min(offsets(f)[2] for f in range(1903,1949)))
    for f in range(43,75):
        c=o.shell_props(f)
        cx=c['center'][0]
        r=c['radius']
        j=o.title_positions(f)
        gap=j[1][0]-j[0][0]-o.WHY_W
        print(f,' '.join('%.1f'%n for n in (j[0][0],j[1][0],gap,j[1][0]-cx+r,cx+r-j[3][0]-o.R0)))
if __name__=='__main__':
    contact()
    overlap()
