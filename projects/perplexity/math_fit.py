"""Nonvisual registration check for the traveling citation and source."""
from machine import *
from frame import *
import answer as an
import film
def check():
    print('contacts')
    ls=[]
    for f in np.arange(488.,528.,.125):
        x,y,w,h,r=an.source_rect(f)
        q=curve(f,an.CLEAR_CLAIM,524,(.28,.01,.18,1.))
        label=curve(f,an.CLEAR_CLAIM,527,(.31,.062,.61,.981))
        xd=mix(an.CITE[0]+an.SCALE*18.,an.PANEL_X+37.*an.PANEL_Z,label)
        sd=mix(11.2*an.SCALE,12.76*an.PANEL_Z,q)
        title=width(an.DOMAIN,sd,485)
        shield=(10.4+5.0)*an.PANEL_Z if q>.63 else 0
        left=xd-x
        right=x+w-xd-title-shield
        ls.append((f,left,right))
    print('domain side margins minima',min(x[1] for x in ls),min(x[2] for x in ls))
    for f in (488,491,494,497,501,507,513,519,527):
        print(ls[(f-488)*8])
    assert min(min(x[1:]) for x in ls)>7.
    print('exposure precision check')
    cases=[[1,2,3],[0,255],[19,37,51,83,98,143,224],[255,255,255,255],[9]]
    for k in cases:
        got=film.integration(np.full((4,4,4),i,dtype='u1') for i in k)
        assert abs(got.mean()-np.mean(k))<=.501,(k,got)
        print(k,float(got.mean()))
if __name__=="__main__":check()
