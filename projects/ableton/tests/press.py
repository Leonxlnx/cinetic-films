"""Read the four real key presses from the encoded spring shot.
The rows are scanned vertically in the decoded picture. A maximum here is an
observed sample, not the underlying continuous-time peak between samples.
"""
from pathlib import Path
import sys,json,re,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import poster
from paths import guard,ROOT,C,F,np,cv
from clockwork import T,FPS
from PIL import Image,ImageDraw,ImageFont

CENTER=(355,777,1191,1611)
RANGE=range(1605,1622)

def edge(strip):
    # The green channel separates the neutral top from both the dark void
    # and steel trim at the left. Require twelve contiguous occupied pixels.
    dark=strip[:,1]
    threshold=float(np.median(dark[100:160]))+10.
    runs=np.convolve((dark[100:752]>threshold).astype('i'),np.ones(12),'valid')
    return int(np.flatnonzero(runs>=12)[0])+100
def inspect(movie,tag,start=0):
    cue=json.loads((ROOT/'cues.json').read_text(encoding='utf8'))
    contacts=[q for q in cue['cues'] if q['role']=='four presses']
    assert len(contacts)==4
    profiles=[];depths=[];photos=[]
    for f,img in poster.selected(movie,[f-start for f in RANGE]):
        guard.budget(ROOT)
        raw=np.asarray(img)
        samples=np.array([np.median(raw[:,x-35:x+35],axis=1) for x in CENTER])
        profiles.append(samples)
        depths.append([edge(column) for column in samples])
        photos.append(img.resize((432,243),Image.Resampling.LANCZOS))
    rgb=np.array(profiles,'u1')
    pos=np.array(depths,'i')
    result=[]
    board=Image.new('RGB',(890,4*286+12),(23,23,23))
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype(str(ROOT/'assets'/'Jost500.ttf'),17)
    for k,c in enumerate(contacts):
        p=int(np.argmax(pos[:,k]))
        expected=c['beat']*T*FPS
        actual=RANGE[p]
        data=dict(key=k+1,beat=c['beat'],planned=c['frame'],deepest=actual,
                   offset_ms=round((actual-expected)*1000./FPS,3),
                   edge_y=pos[:,k].tolist())
        result.append(data)
        y=k*286+12
        board.paste(photos[p],(10,y))
        # One vertical profile per frame, in chronological order.
        scan=rgb[:,k,176:905].transpose(1,0,2)
        scan=Image.fromarray(np.ascontiguousarray(scan)).resize((425,243),Image.Resampling.NEAREST)
        board.paste(scan,(454,y))
        x=454+round(25.*(expected-RANGE[0]+.5))
        draw.line((x,y,x,y+34),fill=(255,188,12),width=2)
        draw.line((x,y+212,x,y+242),fill=(255,188,12),width=2)
        at=454+round(25.*(p+.5));d=y+round((pos[p,k]-176)/3.)
        draw.ellipse((at-4,d-4,at+4,d+4),outline=(252,249,235),width=2)
        draw.text((10,y+249),f'Key {k+1}     /    deepest at frame {actual}',font=font,fill=(245,244,238))
        draw.text((454,y+249),f'Planned contact    /    {expected:.2f} frames',font=font,fill=(255,188,12))
    board.save(F/f'press-{tag}.jpg',quality=97,subsampling=0)
    (C/f'press-{tag}.json').write_text(json.dumps(dict(start=RANGE[0],actions=result),indent=2),encoding='utf8')
    print('Observed key maxima relative to scheduled contacts in ms',[q['offset_ms'] for q in result],flush=True)
    assert all(abs(q['offset_ms'])<1000./FPS for q in result)
    return result
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--start',type=int,default=0)
    args.add_argument('--tag',default='final')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.tag):args.error('Use a short identifier')
    inspect(ROOT/opts.movie,opts.tag,opts.start)

