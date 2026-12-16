from signature import *
ENTRY_VIEW=np.array([M.BULLET_X+332./5.90,M.BULLET_Y+M.LH,5.90,0.])
PAPER_VIEW=np.array([M.W*.5,M.H*.5,2.25,0.])
ANSWER_VIEW=np.array([210.,151.,3.02,0.])
TAIL_VIEW=np.array([M.BULLET_X+326./5.91,M.BULLET_Y+M.LH,5.91,0.])
def output_cam(t):
    return ENTRY_VIEW+(PAPER_VIEW-ENTRY_VIEW)*ease(t,30.8167,31.723,1.87)+(ANSWER_VIEW-PAPER_VIEW)*ramp(t,31.94,33.04)+(TAIL_VIEW-ANSWER_VIEW)*ease(t,33.16,33.85,1.81)
class Return(Signature):
    sign_style=2
    counter_style=3
    def results(self,t):
        if t<33.85:
            view=output_cam(t)
            self.app(t,view=view,final=True)
            self.gl.enable(gl.BLEND)
            self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            x,y,z,_=view
            self.view=camera()
            self.t=t
            for i in range(3):
                word=np.array([M.BULLET_X-x,M.BULLET_Y+M.LH*i-y])*z+[960.,540.]
                self.title(i,word,M.FONT*z)
                self.stamp(word+M.FONT*z*DEST,.139*M.FONT*z)
            return self.finish()
        self.prepare(t)
        x,y,z,_=TAIL_VIEW
        for i in range(3):
            word=np.array([M.BULLET_X-x,M.BULLET_Y+M.LH*i-y])*z+[960.,540.]
            size=M.FONT*z
            start=word+size*DEST
            local=t-i*.058
            receive=ease(local,33.857,34.355,1.42)
            heat=ramp(local,33.891,34.235)
            if receive<1.:
                self.title(i,word,size,mode=1,stop=start,sweep=(receive,0.),arc=263.-312.*i,shade=(.08+.43*i,0.))
            swing=ease(t,34.043,35.244,1.91)
            arm=(i-1)*mix(z*M.LH,223.,swing)
            mid=mix(np.array([start[0],540.-.033*size]),np.array([960.,540.]),swing)
            a=swing*pi*.5
            dest=mid+arm*np.array([sin(a),cos(a)])
            radius=mix(.139*size,59.,heat)
            self.stamp(dest,radius,heat*.93,.09+.4*i)
        return self.finish()
    def frame(self,t):
        if t<17.25:return self.app(t)
        if t<26.25:return Pick.frame(self,t-17.25)
        if t<30.50:return self.resolve(t-26.25)
        if t<35.25:return self.results(t)
        return self.sign(t,self.sign_style)
if __name__=='__main__':
    opt=args()
    check(Return(opt.width,opt.look),opt)

