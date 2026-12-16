"""Close and medium views of the reconstructed control cases at native size."""
from projection import *
from detail import panel_data
import bench,strip
def center(k,p,scene):
    t=k/60.
    if t<15.:
        f=bench.frame(t,scene.thru.wb.dot)[0]
    elif t<24.5:f=strip.OPEN
    else:f=strip.layout(t)
    return 960+1920*(p[0]-f[0])/f[2],540+1920*(p[1]-f[1])/f[2]
def compare(scale=2.):
    scene=Native(scale)
    readout=scene.thru.wb.numbers;bar=scene.strip.bar
    original=scene.lens.texture('readout');toolbar=scene.lens.texture('strip')
    reportdir=ROOT/'research'/'loupe';reportdir.mkdir(exist_ok=True)
    keys={384:(1173.,288.),458:(1001.,134.),473:(1001.,176.),550:(806.,148.),566:(1078.,103.),689:(921.,451.),732:(1106.,451.),
          1352:(1100.,99.),1469:(1103.,199.),1523:(480.,664.),1612:(930.,235.),1644:(925.,376.),1691:(1087.,498.),1744:(905.,199.)}
    w=562;h=168
    photos={}
    for k,target in keys.items():
        budget(ROOT)
        xp,yp=center(k,target,scene)
        x=int(np.clip(round(xp)-w//2,0,1920-w));y=int(np.clip(round(yp)-h//2,0,1080-h))
        images=[]
        for detail in (False,True):
            scene.lens.detail.enabled=detail
            scene.thru.wb.numbers=readout if detail else original
            scene.strip.bar=bar if detail else toolbar
            p=scene.frame(k,2)
            images.append(Image.fromarray(p[y:y+h,x:x+w]))
        photos[k]=images
    print(report(ROOT),flush=True)
    for i in [0,1]:
        out=Image.new('RGB',(2*w+4,7*(h+20)),(10,13,16));pen=ImageDraw.Draw(out)
        for j,k in enumerate(list(keys)[7*i:7*i+7]):
            for dx,p in enumerate(photos[k]):
                x=(w+4)*dx;y=(h+20)*j
                out.paste(p,(x,y));pen.text((x+3,y+h+2),f"{'AB'[dx]}     {k}     {k/60.:.3f}s",(187,205,225))
        out.save(reportdir/f'ui-{i+1}.png')
def seed():
    from register import Lift,SEED_TIME
    lens=Device(1536);scene=Lift(lens)
    a=lens.output(lambda t,tm:scene.open(t,tm,letters=False,design=3),SEED_TIME)
    b=np.load(TEX/'sky-photo.npy')
    d=cv.absdiff(a,b)
    print('Seed pixel differences',int(np.count_nonzero(d)),'peak',int(d.max()),flush=True)
if __name__=='__main__':
    import subprocess as sp
    if len(sys.argv)>1:
        if sys.argv[1]=='seed':seed()
        elif sys.argv[1]=='review':compare()
    else:
        panel_data()
        for arg in ['seed','review']:
            sp.run([sys.executable,str(ROOT/'uireview.py'),arg],check=True)
