"""Check the two inversions of back and forth.

Measure the signed gap from the moving edge of the paper to the front and back
of the next letter at every shutter sample. At fixed depth the bending term is
linear in the glyph coordinates, so the extremum lies on the convex hull.
"""
from contacts import Markers,noop
from turn import Front,lead_forms
from movie import *
from receipt import save
from PIL import Image,ImageDraw
from blurstudy import Detail
import cv2 as cv
cv.setNumThreads(1)

@lru_cache(None)
def hull(tag):
    letters,k,ls=lead_forms[tag]
    p=np.vstack(outline(letters,k,ls)[1])
    q=cv.convexHull(p.astype('f4')).reshape(-1,2)+[4./512,.302]
    h=np.tile(q,(25,1))
    v=np.repeat(np.linspace(0,1,25),len(q))[:,None]
    return np.c_[h,np.zeros(len(v))],v

class Inversion(Markers):
    approach=noop
    textures={'coverage':True}
    dark_turn=1
    def art(self,key,c,size,tilt=0.,mode=0,**opts):
        assert key=='coverage'
        self.word='forth' if mode==8 else 'back'
        self.half=size[0]*.5
        self.sign=-1. if mode==8 else 1.
        self.axis=np.array([cos(radians(tilt)),sin(radians(tilt))])
        self.origin=np.array(c)
    def single(self,t,k,pos,z,angle,twist,relief):
        self.tag=k
        if k!=self.word:return
        Front.single(self,t,k,pos,z,angle,twist,relief)
    def solid(self,k,z,view,push,flex):
        mask,d=hull(k)
        _,w,_=self.lead_load(k)
        q=(mask-[w*.5,0,0])*z
        p=q+np.asarray(push)*d*z
        u=d[:,0]
        p[:,0]+=flex*u*(1.-u)*(-.12*q[:,1]-76.)
        p[:,1]+=flex*(u-.5*u*u)*(.12*q[:,0]+34.)
        l=view['lens']
        s=p@view['spin'].T+view['move']-view['eye']
        screen=s[:,:2]*(l/(l-s[:,2:]))+[960.,540.]+view['focus']
        count=np.count_nonzero(u==0.)
        distance=self.half+self.sign*((screen-self.origin)@self.axis)
        j=distance.argmin()
        self.gap=dict(at=self.t*60.,word=k,frame=round(self.t*60.),
                      front=float(np.min(distance[:count])),rim=float(distance[j]),
                      depth=float(u[j]),xy=screen[j].tolist(),
                      nearest_edge=(screen[j]-self.axis*self.sign*distance[j]).tolist())
def inspect():
    scene=Inversion()
    data=[]
    for f in [*range(144,185),*range(242,279)]:
        budget(ROOT)
        for t in shutter(f):
            scene.word=None
            scene.gap=None
            Front.kinetic(scene,t)
            if scene.gap:data.append(scene.gap)
    mark={}
    for word in ('back','forth'):
        entries=[r for r in data if r['word']==word]
        seen=[r for r in entries if 0.<r['xy'][0]<1920. and 0.<r['xy'][1]<1080.
              and 0.<r['nearest_edge'][0]<1920. and 0.<r['nearest_edge'][1]<1080.]
        mark[word]=dict(tested=len(entries),on_sensor=len(seen),
                        tightest_rim=min(seen,key=lambda n:n['rim']),
                        tightest_face=min(seen,key=lambda n:n['front']))
        print(mark[word],flush=True)
    save(V/'inversion.json',dict(records=mark,note='Oriented edge distance in sensor pixels from each page to the closest approaching glyph. Positive clearances put the word on the intended page.'))
    shot=Detail(304)
    grid=Image.new('RGB',(912,390),(19,20,27))
    pen=ImageDraw.Draw(grid)
    for i,info in enumerate(mark.values()):
        closest=info['tightest_rim']
        center=closest['frame']
        for j,f in enumerate((center-1,center,center+1)):
            budget(ROOT)
            point=min([r for r in data if r['frame']==f],key=lambda q:q['rim'])
            shot.zone(*(.5*(np.asarray(point['xy'])+point['nearest_edge'])))
            pic=Image.frombytes('RGB',shot.crop,shot.expose(shutter(f)))
            grid.paste(pic,(304*j,195*i))
            pen.text((304*j+7,195*i+175),f"F{f}   {point['rim']:.2f} px",fill='white')
    grid.save(V/'inversion.png')
if __name__=='__main__':inspect()

