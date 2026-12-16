"""Where's the yellow? Original 2025 NotebookLM Mind Maps launch study."""
from reply import *
END_FRAME=2730
CUTS=(0,frame(9.5),frame(21.99),frame(33.78),frame(43.5),frame(46.65),frame(54.2),END_FRAME)
def signature():
    # Keep the original symbol, proportions, lettering and spacing together.
    # Lift the slightly blue-tinted paper in the reference image to white.
    rgb=logo().astype(np.float32)
    luma=rgb.mean(axis=2)
    high=np.clip((luma-228.)/20.,0.,1.)
    paper=high*high*(3.-2.*high)
    cleared=np.rint(rgb+(255.-rgb)*paper[:,:,None]).astype(np.uint8)
    # Enlarge once. Mip selection then follows the animated scale, without
    # dark ringing in a light letter edge or any redrawing of the logo.
    enlarged=cv.resize(cleared,None,fx=4,fy=4,interpolation=cv.INTER_CUBIC)
    return np.maximum(enlarged,cleared.min(axis=(0,1)))
def feature():
    p,c=ui.page(720,184,4,0)
    label(c,'Mind Maps',360.,92.,132.,0xffffff,565,-.011,.5,opt=144)
    return ui.result(p)[:,:,0]
class Film(Reply):
    lockup=0.
    cadence=1.
    def sample(self,b,j,v):
        if b<43.5:
            super().sample(b,j,v)
            return
        if b<46.65:
            self.draw(self.load('wind',('color.glsl','fill.glsl','wind.frag')),self.play,
                {'inkWords':self.texture('active words',wordmask)},
                time=b,jitter=j,weight=v)
            return
        gates={'title':self.texture('yellow',yellowStage)}
        if b<54.2:
            self.draw(self.load('union',('color.glsl','face.glsl','fill.glsl','union.frag')),self.play,gates,
                time=b,jitter=j,weight=v,cadence=self.cadence)
            return
        gates['official']=self.texture('official',signature,True)
        gates['feature']=self.texture('feature',feature,True)
        self.draw(self.load('close',('color.glsl','face.glsl','close.frag')),self.play,gates,
            time=b,jitter=j,weight=v,lockup=self.lockup,cadence=self.cadence)

