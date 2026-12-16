from gate import *
import desktop
original=desktop.userbubble
def test(scene,size,runner,mode):
    def stylize(g,txt,l,y,w=182.,r=20.,a=1.):
        if txt!=PHONE_C or not mode:return original(g,txt,l,y,w,r,a)
        f=scene.now*60.
        if f<1543. or f>=1561.:return original(g,txt,l,y,w,r,a)
        k=1.-snap(f,1543.,1559.)
        overshoot=punch(f,1549.5,4.,7.)
        if mode==1:
            turn=k*.076-.027*overshoot
            dx=-.5*w*turn
            dy=r*(k*.319-.1*overshoot)
            tone=blend(0xf1f1f2,0xe3edff,k*.44)
            g.tile(l+dx,y+dy,w-2.*dx,r*2.35-2.*dy,r*(1.-.145*k),tone,a)
        else:
            width=w*(1.+.45*k-.065*overshoot)
            hh=r*2.35*(1.-.177*k+.071*overshoot)
            dx=(w-width)*.5;dy=(r*2.35-hh)*.5
            g.tile(l+dx,y+dy,width,hh,r*(1.-.16*k),0xf1f1f2,a*(1.-.43*k))
        g.text(txt,l+r*.92,y+r*1.16,16.,'text',FG,a,track=-.009)
    desktop.userbubble=stylize
    for i,f in enumerate((1542,1543,1546,1550,1556)):
        room()
        pic=scene.picture(f).resize((size,round(size*9/16.)),Image.Resampling.LANCZOS)
        mid=pic.height//2
        y=i*131
        runner.paste(pic.crop((0,mid-57,size,mid+57)),(mode*size,y))
        ImageDraw.Draw(runner).text((mode*size+4,y+115),f'F{f}  {mode}',font=font(11))
    desktop.userbubble=original
if __name__=='__main__':
    c=Camera(FORMATS['final'])
    result=Image.new('RGB',(3*390,5*131),'#161720')
    for j in range(3):test(c,390,result,j)
    c.finish()
    result.save(V/'pressure-note.png')
