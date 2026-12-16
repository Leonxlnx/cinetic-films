from gate import *
import desktop,ask
prior=desktop.userbubble
base=ask.request_cameras
render=ask.desktop
def dims(g,txt,r=20.,right=815.):
    w=g.press.measure(txt,16.,'text',-.009 if txt==PHONE_C else -.008)[0]+1.84*r
    return right-w,w
def comparison(scene,k,rows,output):
    def cameras(q):
        clip,record=base(q)
        if k:
            l,w=dims(q,PHONE_C)
            record=fit(l+w*.5,171.+23.2,5.08*17.35/16.,960.,522.)
        return clip,record
    def bubble(g,txt,l,y,w=182.,r=20.,a=1.):
        if not k:return prior(g,txt,l,y,w,r,a)
        l,w=dims(g,txt,r)
        f=scene.now*60.
        if txt!=PHONE_C or not 1543.<=f<1558. or k==1:return prior(g,txt,l,y,w,r,a)
        hold=1.-snap(f,1543.,1558.)
        bounce=punch(f,1549.5,4.,7.)
        if k==2:
            dx=hold*2.9-bounce*1.16
            span=hold*39.4-bounce*5.2
            lift=hold*4.4-bounce*1.07
        else:
            dx=hold*8.6-bounce*1.12
            span=2.*dx
            lift=hold*5.1-bounce*1.27
        g.tile(l-dx,y+lift,w+span,2.35*r-2.*lift,r-.6*lift,0xf1f1f2,a)
        g.text(txt,l+r*.92,y+r*1.16,16.,'text',FG,a,track=-.009)
    def take(sc,state):
        render(sc,state)
        f=scene.now*60.
        if k and 1543.<=f<1573.:
            hush=1.-coast(f,1552.,1573.)
            sc.near((960.,522.,1086.,331.),hush,92.,314.,rad=31.,fog=.48,wash=.0)
    ask.desktop=take
    ask.request_cameras=cameras
    desktop.userbubble=bubble
    width=334
    for i,f in enumerate(rows):
        room()
        pic=scene.picture(f).resize((width,188),Image.Resampling.LANCZOS)
        pen=ImageDraw.Draw(output)
        y=i*161
        output.paste(pic.crop((0,21,width,165)),(width*k,y))
        pen.text((width*k+4,y+145),f'F{f}  {k}',font=font(11))
    ask.desktop=render
    ask.request_cameras=base
    desktop.userbubble=prior
if __name__=='__main__':
    c=Camera(FORMATS['preview'])
    rows=(1542,1543,1548,1556,1563,1572)
    output=Image.new('RGB',(334*4,len(rows)*161),'#232531')
    for txt in [PHONE_C,TAG_C,'Open the Aster site.']:print(txt,dims(c.ui,txt))
    for k in range(4):comparison(c,k,rows,output)
    c.finish()
    output.save(V/'pressure-note-c.jpg',quality=97,subsampling=0)
