"""A site's first cover extends from the published address in ten pleats."""
from specimen import *
PLEATS=10
def feed(t):
    x,y=point(GO,1321.,92.)
    w=width(SITE_DOMAIN,12.,'Text',-.012)*view(GO)[2]
    attrs=trace([
        (GO,x+w*.5,y,w,.0,.0,.0),
        (15.813,x+w*.5-24.,y+17.,w*1.03,-.034,.046,.026),
        (15.971,927.,542.,1908.,-.18,.154,.107),
        (16.15,986.,584.,2384.,-.318,.126,.069),
        (16.338,980.,510.,2276.,.097,-.076,-.045),
        (16.55,957.,537.,2036.,.014,-.011,-.014),
        (16.8,960.,540.,1921.92,.0,.0,.0),
    ],t)
    return dict(extent=tuple(attrs[:3]),axisRot=tuple(attrs[3:]),clock=t,pleats=PLEATS)
class Leaf:
    def __init__(self,ctx,q):
        self.ctx=ctx
        n=111 if q else 43
        coords=np.array(np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,7)),'f').transpose(1,2,0).copy()
        p=self.p=program(ctx,'fold.vert','fold.frag')
        send(p,dict(pages=4,pulp=9,stone=6))
        self.start=ctx.vertex_array(p,[(ctx.buffer(coords),'2f','coord')],ctx.buffer(tris(7,n)))
    def draw(self,t):
        send(self.p,feed(t))
        self.start.render(instances=PLEATS)
