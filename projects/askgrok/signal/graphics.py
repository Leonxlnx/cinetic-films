"""Measure the type and the silhouettes in the same 1080p gate as the broadcast cut."""
from studio import *
ROSTER=['13','launch','04','07','22','01','05','17','15','08','03','02','06','24','11','19']
def profile_draw(c,key,x,y,size,body=None,marks=0xFFFFFF,opacity=1):
    paths,colour,scale=profile(key)
    with save(c):
        k=scale*size/237.77
        c.translate(x,y);c.scale(k,k);c.translate(-CENTER,-CENTER)
        for i,path in enumerate(paths):c.drawPath(svgpath(path),ink(marks if i else (colour if body is None else body),opacity))

def coat(tile=352):
    # Two independent signed distances for the native profile silhouette and white marks.
    # A margin keeps bilinear filtering independent on every tile.
    tex=np.zeros((4*tile,4*tile,4),'uint8')
    col=np.zeros((2,16,4),'uint8')
    for i,key in enumerate(ROSTER):
        paths,colour,scale=profile(key)
        def mask(ids):
            sf=sk.Surface(tile*3,tile*3)
            c=sf.getCanvas();c.clear(0);c.translate(1.5*tile,1.5*tile)
            v=tile*3.*.753*scale/237.77
            c.scale(v,v);c.translate(-CENTER,-CENTER)
            for k in ids:c.drawPath(svgpath(paths[k]),ink(0xffffff))
            arr=pix(sf.makeImageSnapshot())[:,:,3]
            d=sdf(arr,3*tile*.753,1.5)
            return pack_dist(cv.resize(d,(tile,tile),interpolation=cv.INTER_AREA)*(2. if ids[0]==0 else 5.))
        x=i%4*tile;y=i//4*tile
        u=tex[y:y+tile,x:x+tile]
        u[:,:,:2]=mask((0,));u[:,:,2:]=mask((1,2))
        col[:,i]=(*rgb(colour),255)
    texture('palette',col);texture('faces',tex)

def opening_masks(w=514,k=-.019,font=INTER):
    def gen(c):
        c.scale(2,2)
        write(c,'Grok Bot',352,88,151,w,k,font,i=0xffffff)
        write(c,'Your team',352,224,87,475,-.025,INTER,i=0xffffff)
        write(c,'of AI agents',352,341,87,475,-.025,INTER,i=0xffffff)
    surf=sk.Surface(1408,800)
    c=surf.getCanvas();c.clear(0);gen(c)
    alpha=pix(surf.makeImageSnapshot())[:,:,3]
    dis=sdf(alpha,2,.56)
    texture('words',pack_dist(dis/24))
    for s,n in [('Grok Bot',151),('Your team',87),('of AI agents',87)]:
        print(s,place(s,0,0,n,w if n==151 else 475,k if n==151 else -.025,font).ink)

if __name__=='__main__':
    print(logo().computeTightBounds())
    if not sys.argv[1:] or 'type' in sys.argv:opening_masks()
    if not sys.argv[1:] or 'logo' in sys.argv:texture('crest',ink_distance())
    if not sys.argv[1:] or 'roster' in sys.argv:coat()
