"""Manual scene review, with the same camera at the same film exposure.

Read Cycles stills from the factory reopen checks and compare to decoded
frames of the final film. The only crop is the inner camera view during
playback. Exclude all UI, labels and shading differences from geometry QA.
"""
from pathlib import Path
import math,json,sys,hashlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from PIL import Image,ImageDraw,ImageFont
from gauges import read as decode
from render import info,signature,utc
from animation import VIEW_RECT
from assemble import require

R=P/'proofs'
W,H=736,414
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def stills(project):
    take={}
    plan=read(P/'source'/'photography.json')
    digest=signature(P/'source'/'photography.json')
    # Both reopens must be of the exact final archive, including the
    # Engraving, UI state and the 655-frame camera plan.
    for path in (R/'linked-E',R/'linked-final'):
        if not (path/'reopen.json').is_file():continue
        row=read(path/'reopen.json')
        if row['sha256']!=project:continue
        require(row['plan_sha256'],digest,'same plan')
        require(row['scripts_disabled'],True,'no scripts')
        require(row['factory'],True,'clean defaults')
        require(row['offline'],True,'offline')
        for s in row['stills']:
            sc=s['scene']
            f=s['frame']
            source=path/s['file']
            require(s['sha256'],signature(source),'native still')
            if sc=='Photography':
                sample=plan['frames'][f-1]
                target=sample['film']
                require(target,f+1965,'retimed photography')
                mark=[(v['scene'],v['caption']) for v in plan['labels'] if v['scene']<=f][-1][1]
            elif sc=='Aperture':
                mark='Playback'
                target=f+1761
            else:raise ValueError(sc)
            take[target]=dict(scene=sc,local=f,film=target,mark=mark,
                         still=str(source.relative_to(P)),sha256=s['sha256'],samples=s['samples'])
    if len(take)<8:raise ValueError('At least eight matched stills required')
    return take

def review():
    guard.budget(P,10)
    path=P/'final.mp4'
    stream=info(path)
    require([stream['width'],stream['height'],stream['avg_frame_rate'],stream['nb_frames']],
            [1920,1080,'60/1','2700'],'native film')
    project=signature(P/'aperture.blend')
    samples=stills(project)
    destination=R/'linked-final'
    rows=sorted(samples)
    report=dict(project_sha256=project,movie_sha256=signature(path),started=utc(),
           note='Cycles opens from factory settings and matched film frames. The film uses its own lights and materials.',
           slots=[],proofs=[])
    n=4; border=8; caption=34; bg=(21,22,23); label=(217,219,218)
    font=ImageFont.load_default(size=17)
    sheets=[]
    for i,(f,pixels) in enumerate(decode(path,1920,rows)):
        if i%n==0:
            k=min(n,len(rows)-i)
            sheet=Image.new('RGB',(2*W+3*border,k*(H+caption)+border),bg)
            draw=ImageDraw.Draw(sheet)
            sheets.append(sheet)
        cy=(i%n)*(H+caption)
        right=2*border+W
        row=samples[f]
        first=Image.open(P/row['still'])
        require(first.size,(W,H),'Cycles resolution')
        frame=Image.fromarray(pixels)
        row['full_frame_rgb_sha256']=hashlib.sha256(pixels).hexdigest()
        if row['scene']=='Aperture':
            x,y,w=VIEW_RECT
            rect=(x,y,x+w,y+w*.5625)
            row['camera_rect']=list(rect)
            second=frame.resize((W,H),Image.Resampling.LANCZOS,box=rect)
        else:
            second=frame.resize((W,H),Image.Resampling.LANCZOS)
        txt=f"Cycles    /    {row['scene']}   {row['local']:03d}    /    {row['samples']} spp"
        draw.text((border+3,cy+7),txt,fill=label,font=font)
        draw.text((right+3,cy+7),f"Film    /    {f:04d}    /    {row['mark']}",fill=label,font=font)
        sheet.paste(first,(border,cy+caption))
        sheet.paste(second,(right,cy+caption))
        report['slots'].append(row)
        first.close()
    for i,b in enumerate(sheets):
        out=destination/f'camera-comparison-{i+1}.jpg'
        b.save(out,quality=97,subsampling=0)
        report['proofs'].append(dict(name=out.name,width=b.width,height=b.height,sha256=signature(out)))
    report['ended']=utc()
    (destination/'camera-comparison.json').write_text(json.dumps(report,indent=2))
    print('Paired',len(rows),'verified native Cycles and movie exposures in',len(sheets),'sheets')

if __name__=='__main__':review()

