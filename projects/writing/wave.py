from ribbons import *
class Pickup(Strip):
    def bank(self,i,t,elev):
        # A sentence stays on screen as its selection lifts clear of Notes.
        pass
    def frame(self,t):
        i=0
        hero_em=432.
        hero_w=hero_em*self.text[i,1][1]
        left=-(hero_w*.485)
        right=left+hero_w
        self.ms.clear(.982,.985,.99,1.)
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        angle=6*sin(.7*t)
        view=dict(spin=g.mat(-7.,-11.+angle,-6.),move=(12.,-8.,0.),eye=(0.,0.,0.),lens=2310.,focus=(0.,0.))
        for j in [-3,-2,-1,1,2,3]:
            q=j%3
            key,w,h=self.text[q,0]
            target=158.
            x=np.linspace(-w*target*.54,w*target*.46,15)
            wave=.0022*(x+920.*t)-.351*j
            z=-400.+290.*np.sin(wave)
            y=np.sign(j)*(366.+(abs(j)-1)*234.+143.*np.cos(wave))
            tilt=32.*np.sin(wave)
            scale=target+13.*np.sin(wave*1.21)
            curve=50.*np.sin(wave*1.28)
            route=np.c_[x,y,z,scale,tilt,curve]
            self.draw_strip(q,0,route,t,view)
        hero=[(left,0,0,hero_em,0,0),(right,0,0,hero_em,0,0)]
        self.draw(f'press{i}',self.ms,n=-1,leftX=left,em=hero_em,t=t,look=self.look,relief=(-62.,25.,-102.),sway=.6,**view)
        b=self.draw_strip(i,1,hero,t,view,20)
        return self.finish()
if __name__=='__main__':
    opt=args()
    check(Pickup(opt.width,opt.look),opt)

