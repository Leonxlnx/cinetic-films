from read_audit import *
from states import compose
import json
def visual():
    c=Camera(FORMATS['final'])
    compose(c,[45,208,248,430,537,664,1128,1225,1377,1420,1482,1543,1551,1566,1603,1663,2187,2311],'approach',3,322)
    before=[]
    for f in [1542.9998,1543.0002]:
        room()
        a=c.picture(f,1,0.)
        with separate(PHONE_C,f):b=c.picture(f,1,0.)
        aa=np.asarray(a).astype('i2'); bb=np.asarray(b).astype('i2')
        ink=np.abs(aa-bb).max(axis=2)
        py,px=np.where(ink>128)
        anchor=[int(px.min()),int(py.min()),int(px.max()),int(py.max())]
        print('anchor',f,anchor,len(px))
        before.append(anchor)
    assert np.abs(np.diff(np.array(before),axis=0)).max()<=1
    save(SEE/'phrase-boundary.json',before)
    c.finish()
if __name__=='__main__':visual()
