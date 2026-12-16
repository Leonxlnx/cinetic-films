"""Each line has its own real ink bounds, baseline and authorized interval.
Only one row is visible per editorial cue. Built as distance fields for print-scale camera moves."""
from studio import *
from desktop import sample
CAPTIONS=[
    ('Media Bot',90,511,-.019),
    ('designs the invite',90,455,-.019),
    ('Demo Day',178,545,-.024),
    ('Friday, 10 AM ET',68,496,-.0117),
    ('One for every guest',104,490,-.021),
    ('You make the call',107,467,-.019),
    ('Thursday',112,490,-.019),
    ('9:00 AM',138,505,-.019),
    ('1,200 invitations sent',103,480,-.019),
    ('A whole team in one chat',90,469,-.022),
]
def build():
    W,H=1408,228
    atlas=np.empty((2*H*len(CAPTIONS),2*W,2),'uint8')
    data=[]
    for i,(s,n,w,k) in enumerate(CAPTIONS):
        def draw(c):
            a=write(c,s,W*.5,H*.5,n,w,k,INTER,i=0xFFFFFF)
            ref=place('Ae',0.,0.,n,w,k,INTER)
            r=[.5*(a.ink[2]-a.ink[0]),.5*(a.ink[3]-a.ink[1]),a.baseline-H*.5,ref.baseline]
            data.append(r)
            print(i,s,'ink',[(round(t,2)) for t in a.ink],'by',np.round(np.array(r),2).tolist(),flush=True)
            assert all((a.ink[2]<W-8,a.ink[0]>8,a.ink[1]>7,a.ink[3]<H-7))
        z=sample(draw,W,H,3)
        m=sdf(z[:,:,3],3,.67)
        atlas[H*2*i:H*2*(i+1)]=pack_dist(cv.resize(m,(W*2,H*2),interpolation=cv.INTER_AREA)/32)
    texture("editorial",atlas)
    with (A/'types.flt').open('wb') as h:
        h.write(struct.pack('<III',len(data),1,4));h.write(np.array(data,dtype='<f4').tobytes())
    (D/'editorial.json').write_text(json.dumps({row[0]:r for row,r in zip(CAPTIONS,data)},indent=1),'utf8')
if __name__=='__main__':build()
