"""Compare map crops with the marker, peak names and contact in view."""
from art import ROOT,A,C,cv,np,paper,rgba,box,blit,rect,width,path,label,toXY,O,disk,sk,g
from inspection import budget,save,V,bar
from pathlib import Path
import art,shutil,json
def point():
    candidates=toXY(np.load(A/'ss38.npy')[:24651][::-1])
    target=np.array([(205.2-18.)/364.*400.,(552.+(370.9-208.)/276.*1010.)/3.])
    index=np.argmin(((candidates-target)**2).sum(axis=1))
    print('Route starts',candidates[0].round(5),'and ends',candidates[-1].round(5),'press',index,candidates[index].round(5),flush=True)
    return candidates[index]/[400.,802.]
def revised():
    dest=C/'map-study'
    dest.mkdir(exist_ok=True)
    for n in ('roads','water'):
        target=dest/(n+'.json')
        if not target.exists():shutil.copyfile(C/(n+'.json'),target)
    def inset(c,s,x,y):
        path(c,[(x-3,y+1),(x,y-3.1),(x+3,y+1)],0,0x6a7268,1.,True)
        start=max(x,13.+.5*width(s,7.2,'Semibold',-.015))
        label(c,s,start,y+7,7.2,0x62685f,'Semibold')
    old=art.peak
    try:
        art.C=dest
        art.peak=inset
        art.cartography.cache_clear()
        return art.cartography()
    finally:
        art.C=C
        art.peak=old
        art.cartography.cache_clear()
def regions(top,f,down):
    lo=np.array([23.+4.24*down,208.+3.32*down])*(1.-f)
    hi=np.array([377.-4.24*down,484.-3.32*down])*(1.-f)+f*np.array([400.,802.])
    src0=np.array([5./364.,top/2406.])*(1.-f)
    src1=np.array([359./364.,(top+1010.)/2406.])*(1.-f)+f
    return lo,hi,src0,src1
def card(artwork,top,circle=None,z=2.):
    surface,c=paper(378,300,z)
    c.translate(12.-23.,12.-208.)
    c.save()
    box(c,23,208,354,276,9)
    blit(c,artwork,18,208,364,276,crop=rect(0,top,1200,1010))
    c.restore()
    if circle is not None:
        x,y=circle
        disk(c,x,y,18,0,1.,1.4)
        disk(c,x,y,17,0xffffff,1.,1.2)
        disk(c,x,y,1.,0)
    return rgba(surface)[:,:,:3].copy()
def compare():
    budget(ROOT)
    data=point()
    base=sk.Image.open(str(C/'cartography-r6.png'))
    plate=revised()
    thumbs=[];feet=[]
    for i,top in enumerate((552,582,594)):
        lo,hi,s0,s1=regions(top,0.,0.)
        tap=lo+(hi-lo)*(data-s0)/(s1-s0)
        print(top,tap.round(6),flush=True)
        art0=plate if i else base
        main=card(art0,top,tap if i else [205.2,370.9],z=2.)
        small=cv.resize(main,(472,375),interpolation=cv.INTER_AREA)
        thumbs.append(np.vstack([bar(472,['Current','Crop  +10 pt','Crop  +14 pt'][i]),small]))
        feet.append(main[266:600,:472])
    save(np.vstack([np.hstack(thumbs),np.hstack(feet)]),V/'map-compare.png')
    moments=[]
    xy=[]
    for b in np.linspace(25.79,26.86,65):
        mt=g.step(b,25.79,26.86)
        progress=g.ramp(b,26.28,27.74)
        d=g.ramp(mt,.01,.17)*(1.-g.ramp(mt,.26,.67))
        lo,hi,s0,s1=regions(552,progress,d)
        expected=lo+(hi-lo)*(data-s0)/(s1-s0)
        drift=np.linalg.norm(expected-[205.2,370.9])
        weight=np.sin(mt*np.pi)
        lo,hi,s0,s1=regions(588,progress,d)
        touch=lo+(hi-lo)*(data-s0)/(s1-s0)
        moments.append([float(b),float(mt),float(progress),float(weight),float(drift),*touch])
    print('Maximum old contact drift',max(q[4] for q in moments),'opacity-weighted',max(q[3]*q[4] for q in moments))
    np.savetxt(V/'map-press.csv',np.array(moments),delimiter=',',header='beat,mapTouch,open,pulse,old_error,revised_x,revised_y',comments='',fmt='%.5f')
if __name__=='__main__':compare()
