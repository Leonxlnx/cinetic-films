from screen import *
def question():
    m=sk.Surface(2048,1428);c=m.getCanvas();c.scale(2,2);c.clear(0xff000000)
    for y,t in enumerate(('Where’s','the','yellow?')):
        label(c,t,81,144+211*y,207,0xffffff,659,-.012,opt=105)
    return m.makeImageSnapshot().toarray()[:,:,0]
def yellowStage():
    return distance(plate('yellow',885,.009,92,8))
class Test(Stage):
    look=0.
    optics=2.
    phrase=2.
    def sample(self,b,j,v):
        self.draw(self.load('scan',('color.glsl','face.glsl','inquiry.glsl','scan.frag')),self.play,
                  {'title':self.texture('yellow',yellowStage),'typeQ':self.texture('question',question,True)},
                  time=b,jitter=j,weight=v,look=self.look,optics=self.optics,phrase=self.phrase)
    def frame(self,f,n=3):
        self.begin()
        for u,x,y in lattice(n):self.sample(beat(f+u*.44),(x,y),1./n)
        return self.finish(f)
if __name__=='__main__':
    s=Test()
    for b in (-.05,.26,.78,1.74,2.51,2.85,3.18,3.51,3.8,4.25,4.8,5.5,6.1,6.5,6.99,7.52,8.52):
        f=frame(b)
        photo=s.still([(beat(f),(0.,0.),1.)],f)
        cv.imwrite(str(F/f'lineA{f}.jpg'),photo,[1,95])
        print(b,f,flush=True)
    s.look=1.
    for b in (3.85,4.2,5.5,6.5,8.47):
        f=frame(b)
        photo=s.still([(beat(f),(0.,0.),1.)],f)
        cv.imwrite(str(F/f'lineB{f}.jpg'),photo,[1,95])
        print('B',b,f,flush=True)

