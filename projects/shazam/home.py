"""The jacket on Recently Found and the same record inside the Library."""
from find import *
from jacket import MATCH,HOME
LAND=60.359
SETTLE=62.01
# Device points follow the public guide. The Library in the product listing
# uses a slightly smaller phone and is rescaled to this same 440pt viewport.
ART=(71.5,784.5)
LIBART=(79.41,325.93)
LIBRARY=(180.73,887.42)
def text_masks(g):
    home=readout.Mask()
    home.type('Recently Found',103.92,714.83,121.43,15.46,'Semibold')
    home.type('Just now',141.6,761.78,49.19,9.97,'Text')
    home.type(TRACK,154.84,782.17,75.56,13.16,'Strong')
    home.type(ARTIST,174.07,804.81,113.86,13.0,'Book')
    home.type('Home',81.72,911.13,32.14,8.94,'Semibold')
    home.type('Library',180.73,911.86,38.61,11.1,'Semibold')
    home.type('Concerts',280.1,911.2,47.42,8.97,'Semibold')
    song=readout.Mask()
    song.status()
    song.type('Artists',179.3,166.56,49.69,11.38,'Semibold')
    song.type('Genres',322.3,166.56,52.43,11.38,'Semibold')
    song.type('Today',49.57,239.82,51.61,17.989,'Semibold')
    song.type(TRACK,188.14,313.02,94.82,16.393,'Semibold',1)
    song.type(ARTIST,198.729,340.123,113.5,13.514,'Book',1)
    # Single-channel supersampled symbols for controlled edge sharpness.
    icon=readout.Mask()
    x,y=LIBRARY
    icon.rect(x-8.47,y-8.28,18.75,19.65,2.38)
    icon.rect(x-6.01,y-11.31,13.69,1.91,.854)
    icon.rect(x-.08,y-3.19,1.54,8.16,.33,0)
    icon.rect(x-.08,y-3.4,4.55,2.42,.619,0)
    icon.oval(x-.79,y+4.4,1.86,0)
    x,y=381.65,895.22
    icon.oval(x-2.25,y-2.24,10.48)
    icon.oval(x-2.25,y-2.24,8.31,0)
    for t in np.arange(.0,7.713,.117):
        icon.oval(x+4.13+t,y+4.23+t,1.251)
    for j in range(3):icon.rect(42.8+3.1*j,160.75+4.71*j,19.4-6.2*j,1.93,.84)
    hi=readout.Mask(k=8)
    hi.type("Library",180.73,911.86,38.61,11.1,'Semibold')
    hi=hi.img.crop((158*8,899*8,205*8,923*8))
    # Keep a high-resolution cut of the selected tab for the closest shot.
    self_type=np.asarray(hi)
    mask=np.stack((home.array(),song.array(),icon.array()),axis=2)
    h,w,_=mask.shape
    tab=g.texture((self_type.shape[1],self_type.shape[0]),1,self_type)
    tex=g.texture((w,h),3,mask)
    for t in (tab,tex):
        t.repeat_x=False;t.repeat_y=False
        t.build_mipmaps()
    return tex,tab

FIELD=np.array([
# beat  focus x y width yaw pitch roll
[56.0,*ART,62.*MATCH,.0,.0,.0],
[56.131,72.04,784.21,60.87,-.57,.14,.037],
[56.348,88.82,777.1,97.72,-9.173,2.631,.932],
[56.737,177.07,777.69,328.,-17.23,7.227,8.643],
[56.963,171.14,776.68,383.,-10.43,6.178,6.11],
[57.218,167.29,773.1,358.3,-4.32,2.083,2.819],
[57.753,163.51,771.04,329.4,1.14,-1.13,-.454],
[58.449,157.68,770.81,312.1,2.76,-1.45,-1.123],
[58.806,153.07,780.56,313.6,3.43,-3.376,-1.93],
[59.11,161.36,848.72,340.1,6.516,-11.34,-5.748],
[59.41,179.1,890.87,203.,-2.613,-12.927,-3.531],
[59.738,180.7,895.7,122.4,-5.7,-8.13,-1.027],
[60.112,180.564,896.307,113.1,-3.36,-4.26,.643],
[60.388,180.629,896.04,119.7,-1.377,-3.26,1.828],
[60.611,180.779,896.91,127.8,1.613,1.978,3.103],
[60.883,186.72,881.34,242.36,8.318,9.343,8.651],
[61.173,199.63,741.33,477.47,11.268,17.18,13.039],
[61.493,205.6,409.87,477.9,14.72,9.832,9.328],
[61.876,167.42,319.61,385.43,6.731,-3.823,1.59],
[62.258,166.53,311.23,352.79,1.712,-2.16,-.217],
[63.27,161.46,308.21,331.1,-1.427,-1.336,-1.06],
[64.433,155.82,305.6,313.7,-4.71,-.54,-1.751],
[65.83,145.82,309.,315.,.0,.0,.0]])
TRAVEL=PchipInterpolator(FIELD[:,0],FIELD[:,1:],axis=0)
def lookup(b):
    x,y,width,yaw,pitch,roll=TRAVEL(min(FIELD[-1,0],max(HOME,b)))
    pos,aim=focus(x,y,width,yaw,pitch)
    t=b-LAND
    hit=gauss(t,.023,.091)
    # The bead follows the optical axis into the note on the tab.
    d=ease(t,-.668,.017)
    dx,dy=(np.array(LIBRARY)-np.array(readout.CENTER))*np.array([1.,-1.])/readout.P
    r=.0834*ease(t,-.663,-.591)*(1.-ease(t,.029,.196))
    drop=(dx+.293*(1.-d),dy+.184*(1.-d),.021+.814*(1.-d),r)
    m=(ease(b,56.094,56.826),ease(t,-.002,.274),hit,ease(t,.047,.623))
    return Call(b,pos,aim,LENS,float(roll),('sun',600.),m,(t,.0,.0,.0),drop,(.0,0.,0.,0.))
class Library(Found):
    def __init__(self,studio,cover=None):
        self.s=studio;self.g=studio.g
        self.labels,self.tab=text_masks(self.g)
        self.cover=cover or sleeve.texture(self.g)
        g=self.g
        src=source('tap.frag')
        block=src[src.index('float safe('):src.index('vec3 headspace(')]
        block+=src[src.index('vec3 glass('):src.index('vec3 status(')]
        prefix=studio.common+source('hooks.glsl')+'\n'+block+'\n'
        surface=source('result.frag')
        support=surface[surface.index('vec3 rail('):surface.index('vec3 set(')]
        bead=src[src.index('vec3 bead('):src.index('void main(')]
        bead=bead.replace('dot(plane,plane)*17.','dot(plane,plane)*123.').replace('droplet.z*2.7','droplet.z*5.91')
        shared=prefix+source('stock.glsl')+'\n'+support+'\n'
        self.shared=shared
        body=shared+source('library.glsl')+'\n'+bead+'\n'+source('home.frag')
        p=g.program(vertex_shader=source('screen.vert'),fragment_shader=body)
        self.controls=p,g.vertex_array(p,[])
        setup(p,clouds=0,fields=1,guides=2,art=3,library=9)
    def draw(self,shot,jitter=(0.,0.)):
        self.s.flatStock=shot.marks[3]
        self.tab.use(9)
        setup(self.controls[0],droplet=shot.droplet,hit=shot.hit)
        return super().draw(shot,jitter)
if __name__=='__main__':
    a=args([56.,56.13,56.37,56.66,56.84,57.22,57.68,58.13,58.637,58.913,
            59.173,59.427,59.674,59.831,60.04,60.18,60.33,60.47,60.71,60.91,
            61.15,61.346,61.527,61.71,61.98,62.31,63.01,64.14],'home')
    reviews(Library(Studio(a.w)),a.b,a.n,a.tag,lookup)

