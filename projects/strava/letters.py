"""Read the smallest actual space between adjacent ink contours at release size."""
from art import ROOT,cv,np,paper,txt,g,rgba,W
from guard import budget
from scipy.spatial import cKDTree
syllables=(
    ('48','Race',496.,-.017,True),
    ('48','Race',496.,.002,True),
    ('STELVIO','Race',1500.,-.023,True),
    ('STELVIO','Race',1500.,-.019,True),
    ('HAIRPINS','Drive',1268.,-.018,True),
    ('FLYOVER','Drive',870.,-.022,False),
    ('RIDE IT','Drive',790.,-.022,False),
    ('AGAIN.','Drive',836.,-.022,False))
def masks(run,face,width,spacing,kern):
    size=width/g.width(run,1.,face,spacing)
    f,tf,u=g.face(face)
    buf=g.hb.Buffer();buf.add_str(run);buf.guess_segment_properties()
    g.hb.shape(f,buf,{'kern':kern,'liga':True})
    x=0.
    for ch,p in zip(run,buf.glyph_positions):
        if ch!=' ':
            z=2.
            size0=int(size*1.1)
            surface,c=paper(size0,size0,z,None)
            txt(c,ch,.24*size,.52*size,size,W,face,spacing,0.)
            mask=rgba(surface)[:,:,3].copy()>127
            edge=mask&~cv.erode(mask.astype('uint8'),np.ones((3,3),'uint8')).astype('bool')
            y,a=np.nonzero(edge)
            yield ch,np.column_stack([a/z+x,y/z])
        x+=size*(p.x_advance/u+spacing)
def measure(*args):
    glyphs=list(masks(*args))
    out=[args[0],args[3]]
    for (l,a),(r,b) in zip(glyphs,glyphs[1:]):
        d,_=cKDTree(a).query(b)
        out.append(f'{l}{r} {d.min()-.5:.1f}')
    print(*out,flush=True)
if __name__=='__main__':
    cv.setNumThreads(1)
    for line in syllables:
        budget(ROOT)
        measure(*line)
