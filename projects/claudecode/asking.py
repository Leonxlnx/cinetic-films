"""Cut on the command. Test which physical point survives the change of scale."""
from proofs import *
from dataclasses import dataclass
import opening

@dataclass(frozen=True)
class Setting:
    size:float
    home:float
    launch:float
    widen:float
    anchor:float
    landing:float
    welcome:float
    shell:float
    hand:float=.0

TEST=(
    Setting(54.,1.,1.314,1.356,319.,398.,52.,46.),
    Setting(60.,1.,1.193,1.226,319.,339.,56.,49.,.58),
    Setting(59.,1.053,1.24,1.283,319.,304.,55.,48.,.31),
    Setting(62.,1.,1.209,1.235,260.,260.,58.,50.,1.0),
    Setting(64.,1.02,1.181,1.214,319.,303.,58.,50.,.78),
    Setting(62.,1.04,1.179,1.218,260.,232.,57.,49.,.12))

def remote(setting,t):
    if setting is TEST[0]:return stage(960.,536.,1.314+.042*ramp(232.,290.,t),ox=747.,oy=618.)
    v=wind(231.,289.,t,.382,2.52)
    visible=wind(232.,278.,t,.405,2.45)
    home=stage(z=setting.home)
    point=home(setting.anchor,618.)
    y=lerp(lerp(536.,point[1],setting.hand),536.,visible)
    z=lerp(setting.launch,setting.widen,ramp(232.,290.,t))
    x=lerp(setting.landing,960.+z*(setting.anchor-(319.+UNIT*setting.size*len(ASK)*.5)),v)
    return stage(x,y,z,ox=setting.anchor,oy=618.)

def physical(c,style,pl,f,full):
    if full:
        c.world('BE583F','E99068',lamp=(1090,260,1160,810),shade=.078,grain=.021)
        c.use(pl)
        chrome(c)
        shell(c,size=style.shell,alpha=.94)
        welcome(c,size=style.welcome)
        shortcuts(c,alpha=.83,size=33. if style is TEST[0] else 35.)
    else:
        c.world(CLI_BG,shade=0.,grain=.004)
        c.use(pl)
    prompt(c,count=len(ASK),size=style.size)
    c.use()
    metrics=c.atlas.text(ASK,'mono',420,0.,126).metrics(style.size)
    width,height,left,top,advance=metrics
    x0,y0=pl(319.+left,618.+style.size*.332+top)
    x1,y1=pl(319.+left+width,618.+style.size*.332+top+height)
    cue=pl(260.,618.)
    return np.asarray([[x0,(y0+y1)*.5],[(x0+x1)*.5,(y0+y1)*.5],[x1,(y0+y1)*.5],cue,[x1-x0,y1-y0]])

def study(tag):
    c=Canvas(W)
    paper=[]
    center=[]
    data=[]
    for j,item in enumerate(TEST):
        guard.budget(ROOT,10)
        values=[]
        for f in (225,234,281):
            pl=stage(z=item.home) if f<234 else remote(item,f)
            c.start(f)
            points=physical(c,item,pl,f,f<234)
            values.append(points)
            pic=c.image()
            paper.append(pic.resize((384,216),Image.Resampling.LANCZOS))
            x,y=map(round,points[0])
            center.append(pic.crop((x-119,y-54,x+196,y+54)))
        x1,x2,x3=values
        change=np.linalg.norm(x2-x1,axis=1)
        result=dict(j=j,points=[q.round(2).tolist() for q in values],changes=change.round(2).tolist())
        data.append(result)
        print(j,'command heights',*[round(float(q[-1,-1]),1) for q in values],
              'centre x',[int(q[1,0]) for q in values],'delta x/y',np.round(x2-x1,1)[:4].tolist())
    make_grid(paper,3).save('proof/'+tag+'.png',compress_level=2)
    make_grid(center,3).save('proof/'+tag+'-native.png',compress_level=2)
    exportjson('test/'+tag+'.json',data)
    c.gpu()
    c.release()

if __name__=='__main__':study(sys.argv[1])

