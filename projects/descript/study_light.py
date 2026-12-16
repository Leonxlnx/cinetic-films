"""Independent lettering checks over the strongest moments of light."""
from words import *
import lamps,ending
def luminosity(x):
    y=x[:,:,:3].astype('f')/255.
    y=np.where(y<=.04045,y/12.92,((y+.055)/1.055)**2.4)
    return y@np.asarray([.0722,.7152,.2126],'f')
def lab(width=1088):
    frames=(2134,2147,2157,2172,2193,2214)
    zoom=width/W
    w,h=636,168
    board,d=layer(w*2+30,(h+40)*len(frames)+6,INK)
    for i,f in enumerate(frames):
        t=f-ending.HIT
        plate=lamps.render('show',t,width,copy=False)
        sheet,c=layer(w,h)
        c.translate(w*.5,h*.5);c.scale(zoom,zoom);c.translate(-CX,-490)
        lamps.slate_ink(c,t)
        alpha=pixels(sheet.makeImageSnapshot())[:,:,3]
        mask=alpha>235
        for j in (0,1):
            c.clear(BLACK);image(c,plate,FULLRECT)
            if j:
                p=sk.Paint()
                p.setImageFilter(sk.ImageFilters.DropShadowOnly(*lamps.SHADE))
                c.saveLayer(center(CX,490,1286,372),p)
                lamps.slate_ink(c,t)
                c.restore()
            back=pixels(sheet.makeImageSnapshot())
            lamps.slate_ink(c,t)
            ready=sheet.makeImageSnapshot()
            fg=pixels(ready)
            levels=(luminosity(fg)[mask]+.05)/(luminosity(back)[mask]+.05)
            stats=np.percentile(levels,[5,50])
            under=(levels<3.).mean()
            x=j*(w+10)+10
            y=i*(h+40)+6
            d.drawImage(ready,x,y)
            label(d,f'F{f}    5% {stats[0]:.1f}    50% {stats[1]:.1f}   under 3   {under:.2%}',
                  x+12,y+h+16,18,CANVAS)
            print(f,'shaded' if j else 'clear',stats.round(2),round(float(under),3))
    jpg(PROOF/'theater-contrast.jpg',board.makeImageSnapshot(),98)
if __name__=='__main__':lab()
