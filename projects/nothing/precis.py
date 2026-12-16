"""Independent design stills and isolated sounds. No sequencer or movie output."""
from diagnostics import *
from soundstage import *
import mix as score_maker
import traceback

def sound_studies():
    for a,b,name,route in [(607,842,'detents','latch'),(1494,1767,'servo','latch'),
                           (2400,2700,'glass-end','glass'),(2400,2700,'latch-end','latch'),
                           (975,1152,'ink-run','latch')]:
        p=score_maker.score(a,b,route)
        x,m=produce(a,b,p)
        wave_audition(x,'study-'+name+'.wav')
        guard.budget(D,10)
    print('Isolated foley and ending studies finished',flush=True)

def joins(ex):
    press=ex.film.binding
    rgb=ex.film.rgb
    t=1095.
    press.flat.use()
    press.printWord.use(0);press.one.use(1)
    press.paper.draw(pressWord=0,phrase=1,pressCenter=ALIGN,gap=GAP,frame=t,
                     alternate=0.,printMap=imprint_matrix(t),shutterPart=.0)
    ink=rgb(press.flat.resolve())
    relief=rgb(press.sample(t))
    t=1350.
    press.src.use((.021,.096,.441,1.))
    press.c.enable(gl.DEPTH_TEST)
    pose=press_motion(t)
    pose.write(press.press)
    press.archive.bind(press.press,0)
    setval(press.press,frame=t,ribMm=RIB,datum=ORIGIN)
    press.obj.render()
    turned=rgb(press.src.resolve())
    card=rgb(press.sample(t))
    pairs=[(1095,ink,relief),(1350,turned,card)]
    page=Image.new('RGB',(1416,2*294),(31,33,39));pen=ImageDraw.Draw(page)
    stats=[]
    for row,(frame,first,second) in enumerate(pairs):
        delta=np.abs(first.astype('i2')-second)
        st=dict(frame=frame,mean=float(delta.mean()),max=int(delta.max()),pct_above_18=float((delta.max(-1)>18).mean()*100.))
        stats.append(st)
        print('Two optical representations at a single time',st,flush=True)
        for col,(label,src) in enumerate([('A',first),('B',second),('Difference x5',np.uint8(np.clip(delta*5,.0,255.)))]):
            tile=Image.fromarray(src).resize((472,266),Image.Resampling.LANCZOS)
            page.paste(tile,(col*472,row*294))
            pen.text((col*472+6,row*294+270),f'{frame} {label}',fill=(210,218,237))
    page.save(P/'align-check.jpg',quality=97,subsampling=0)
    (P/'align-check.json').write_text(json.dumps(stats,indent=2),encoding='utf8')

def lighting(ex):
    page=Image.new('RGB',(2*702,2*419),(24,30,39));pen=ImageDraw.Draw(page)
    for j,f in enumerate((34,204)):
        for i,k in enumerate((.0,.81)):
            ex.film.b.shade=k
            data=ex.rgb(f)
            tile=Image.fromarray(data).resize((702,395),Image.Resampling.LANCZOS)
            x=702*i;y=419*j;page.paste(tile,(x,y))
            pen.text((x+4,y+399),f'{f}   softbox {k:.2f}',fill=(212,220,241))
            write_jpg(data,f'key-{f}-{i}.jpg',97)
    page.save(P/'key-two.jpg',quality=97,subsampling=0)

def stills():
    ex=Exposure(1920,quality=2,study=True,samples=4)
    try:
        joins(ex)
        lighting(ex)
        cases=[(56,1001,489),(57,999,489),(163,719,817),(724,1057,690),
              (898,1032,540),(900,1032,540),(1073,454,465),(1226,730,565),
              (1313,1044,519),(1334,1235,621),(1517,970,550),(1518,970,550),
              (1852,977,442),(2050,960,540),(2223,960,540),(2286,916,485)]
        sheet=Image.new('RGB',(4*405,4*252),(25,33,39));pen=ImageDraw.Draw(sheet)
        crops=Image.new('RGB',(4*405,4*252),(25,33,39));note=ImageDraw.Draw(crops)
        for i,(frame,x,y) in enumerate(cases):
            start=time.monotonic()
            data=ex.rgb(frame)
            write_jpg(data,f'test-{frame}.jpg',96)
            col=i%4;row=i//4
            tile=Image.fromarray(data).resize((404,227),Image.Resampling.LANCZOS)
            crop=Image.fromarray(data).crop((x-202,y-113,x+202,y+114))
            sheet.paste(tile,(col*405,row*252));crops.paste(crop,(col*405,row*252))
            for p in (pen,note):p.text((col*405+6,row*252+230),f'{frame}   {x} {y}',fill=(214,226,240))
            print('Still',frame,round(time.monotonic()-start,3),'s',flush=True)
            guard.budget(D,10)
        sheet.save(P/'precis.jpg',quality=97,subsampling=0)
        crops.save(P/'precis-detail.jpg',quality=98,subsampling=0)
    finally:ex.release()
if __name__=='__main__':
    ok=True
    for fn in (stills,sound_studies):
        try:fn()
        except Exception:
            ok=False;traceback.print_exc()
    print('Independent studies finished',ok,guard.report(D),flush=True)
    if not ok:sys.exit(1)
