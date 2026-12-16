"""Follow the edit at one still per 80 BPM beat and hear the spaces between cuts."""
from inputs import *
from receipt import jsonread,save
from cuecheck import decoded
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from movie import Film,shutter,LENGTH
from master import picture
import argparse

BEAT=45
COLORS={'dot':'#f69348','press':'#9cbafa','motion':'#e284c0','edit':'#f3f4f7'}
def cue_color(event):
    source=event['source']
    if source.startswith('dot')or source=='triplet.wav':return 'dot'
    if source.startswith(('mouse','cap','click','clap')):return 'press'
    if event['role']=='music':return 'edit'
    return 'motion'
def bars(o):
    assert LENGTH==58*BEAT
    src=V/(o.key+'.m4a')
    snd=decoded(src)
    cues=jsonread(V/(o.key+'-cues.json'))
    scene=Film(576,2)
    w,h=256,144
    band=35
    font=ImageFont.truetype(str(ROOT.parent/'assets/Text.ttf'),12)
    text=ImageFont.truetype(str(ROOT.parent/'assets/Semibold.ttf'),15)
    note=Image.new('RGB',(4*(w+5)+17,60+5*(h+band)+11),(20,21,24))
    pages=[]
    stats=[]
    for j,f in enumerate(range(0,LENGTH,BEAT)):
        budget(ROOT)
        page,bar=divmod(j,20)
        if len(pages)<=page:
            board=note.copy()
            d=ImageDraw.Draw(board)
            d.text((11,8),f'Writing Tools    /    80 BPM    /    {page+1} of 3',font=text,fill='white')
            d.text((11,31),'45 frames per beat. Each waveform runs from this image to the next.',font=font,fill='#D4D4D8')
            for n,label in enumerate(('dot','press','motion','edit')):
                x=588+109*n
                d.ellipse((x,33,x+8,41),fill=COLORS[label])
                d.text((x+14,29),label,font=font,fill='white')
            pages.append(board)
        x=11+(bar%4)*(w+5)
        y=60+(bar//4)*(h+band)
        samples=shutter(f)
        panel=Image.frombytes('RGB',scene.sz,scene.expose(samples)).resize((w,h),Image.Resampling.LANCZOS)
        board.paste(panel,(x,y))
        section=snd[f*800:(f+BEAT)*800]
        levels=np.sqrt(np.mean(section.reshape(200,180,2)**2,axis=(1,2)))
        base=y+h+21
        d.text((x+2,base-15),f'F{f}',font=font,fill='#e7e7ec')
        for k,rms in enumerate(levels):
            d.line((x+49+k,base-round(15.*(rms/.57)**.62),x+49+k,base),fill='#8b90a0')
        entries=[]
        for i,event in enumerate(cues):
            points=[event['frame']]
            if event['source']=='triplet.wav':points=[event['frame']+k*5.625 for k in (-1,0,1)]
            for when in points:
                if f<=when<f+BEAT:
                    u=round(x+49+199*(when-f)/BEAT)
                    kind=cue_color(event)
                    d.line((u,base+2,u,base+6),fill=COLORS[kind],width=2)
                    entries.append(dict(cue_index=i,frame=when,kind=kind))
        stats.append(dict(frame=f,exposures=len(samples),rms=float(np.mean(section**2)**.5),events=entries))
    for j,board in enumerate(pages):board.save(V/(o.key+f'-beats-{j+1}.png'))
    assert {q['cue_index']for v in stats for q in v['events']}==set(range(len(cues)))
    save(V/(o.key+'-beats.json'),dict(picture=picture(),audio=digest(src),cues=digest(V/(o.key+'-cues.json')),
        method='The nearest frame at each beat starts an interval of 0.75 seconds. Waveforms show decoded stereo RMS in 3.75 ms bins with power 0.62 for visibility. Ticks show scheduled contacts, including the three pitches in one button cue.',beats=stats))
    print(len(stats),'beats and',len(cues),'scheduled events',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a3')
    bars(p.parse_args())

