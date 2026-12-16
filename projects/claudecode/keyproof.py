"""Verify each typed prefix before exposure and compare key design poses."""
from proofs import *
import opening
import firstlight
import replay
import approval

def stamp_ink(text):
    font=face('mono',420,PROMPT_RES)
    img=Image.new('L',(2200,240))
    ImageDraw.Draw(img).text((40,156),text,font=font,anchor='ls',fill=255)
    return np.asarray(img)

def prefixes(text):
    pens,stops,centre=prompt_metrics(text)
    complete=stamp_ink(text)
    silhouette=np.max(complete,axis=0)
    coordinates=np.arange(complete.shape[1])+.5
    results=[]
    for i,cut in enumerate(stops):
        wanted=stamp_ink(text[:i])
        door=40.+cut*PROMPT_RES
        copy=complete*(coordinates<door)
        active=np.flatnonzero(silhouette)
        nearest=float(np.min(abs(active+.5-door)))
        assert np.array_equal(copy,wanted)
        former=40.+UNIT*(i+.075)*PROMPT_RES
        extra=np.count_nonzero(complete*(coordinates<former)!=wanted)
        results.append(dict(n=i,advance=pens[i]*PROMPT_RES,door=door-40.,guard=nearest,
                     previous_extra_pixels=int(extra)))
    print(text,'prefixes',len(results),'minimum guard',min(q['guard'] for q in results),
          'former partial pixels',sum(q['previous_extra_pixels'] for q in results))
    return results

def focus(f):
    if f<234:
        pl=firstlight.plate_at(f) if f<190 else flat
        n=sum(f>=a for a in opening.FIRST_TAPS)
        points=prompt_metrics(ASK)[0]
        return pl(319.+points[n]*opening.PROMPT_SIZE+4.,618.)
    if f<340:return opening.catch(f),opening.aim(f)(319.,618.)[1]
    n=sum(f>=a for a in approval.NEXT_TAPS)
    return approval.updated_pose(f)(319.+prompt_metrics(CHECK)[0][n]*58.+4.,960.)

def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    results=dict(first=prefixes(ASK),second=prefixes(CHECK),picks=[])
    l=opening.aim(234.)
    assert l(260.,618.)==(260.,618.)
    centre=319.+prompt_metrics(ASK)[2]*opening.PROMPT_SIZE
    assert abs(opening.aim(292.)(centre,618.)[0]-960.)<1e-6
    pictures=[]
    cues=[]
    for f in (168,188,192,201,205,225,234,264,292,307,319,1218,1225,1232,1291):
        if len(pictures)%3==0:guard.budget(ROOT,10)
        centre=focus(f)
        c.start(f)
        replay.show(c,a,f)
        pic=c.image()
        x,y=map(round,centre)
        x=int(clamp(x,161,W-130))
        y=int(clamp(y,81,H-81))
        pictures.append(pic.resize((352,198),Image.Resampling.LANCZOS))
        cues.append(pic.crop((x-161,y-80,x+129,y+80)))
        results['picks'].append(dict(f=f,point=list(centre)))
    exportjson('test/'+tag+'.json',results)
    make_grid(pictures,3).save('proof/'+tag+'-screen.jpg',quality=97,subsampling=0)
    make_grid(cues,5).save('proof/'+tag+'-native.png',compress_level=2)
    c.gpu()
    c.release()
if __name__=='__main__':study(sys.argv[1])

