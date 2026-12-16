from states import *
class TestLight(Camera):
    amount=.0
    def stage(self,t):
        x,y,s,v=source_light(t*60.)
        self.needle=(x,y,s,v*self.amount)
        cut(self,t*60.)
def inspect():
    scene=TestLight(FORMATS['final'])
    frames=[27,45,56,1047,1199,1232,1269,1305,1348]
    modes=[.0,.585,1.08]
    w,h=337,174
    out=Image.new('RGB',(3*w,(h+20)*len(frames)),'#202229')
    pen=ImageDraw.Draw(out)
    face=font(11)
    for i,f in enumerate(frames):
        room()
        x,y,*_=source_light(f)
        l=round(x-w*.5+19);t=round(y-h*.5+36)
        for j,k in enumerate(modes):
            scene.amount=k
            picture=scene.picture(f)
            at=(w*j,(h+20)*i)
            out.paste(picture.crop((l,t,l+w,t+h)),at)
            pen.text((at[0]+5,at[1]+h+2),f'{f}   {k:.2f}',font=face,fill='white')
    out.save(V/'needle.png')
    scene.finish()
if __name__=='__main__':inspect()
