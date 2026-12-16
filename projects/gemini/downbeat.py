"""Calibrated motion and click check. Each pictured center falls on the waveform
at the corresponding time. Use contacts.py and matches.py on the same cut first.
"""
import re,sys
import reels as r
from reels import D,FPS,RATE
import json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from timing import PRESS,EXPORT,OPEN,CHOOSE

LABELS=('Send','Export to Sheets','Open Sheets','Select row 2')
KEYS=('Send the prompt','Click Export to Sheets','Open Sheets','Select the earliest show')
def face(size,weight=460):
    f=ImageFont.truetype(str(D/'type/googlesans.ttf'),size)
    f.set_variation_by_axes([18,weight,0])
    return f

def listen(file):
    # A single fixed monitor filter for all four pairs, no source subtraction.
    cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1',
         '-i',str(file),'-map','0:a:0','-vn','-ar',str(RATE),'-ac','2',
         '-af','highpass=f=1800:p=2,lowpass=f=9900:p=2','-f','f32le','-']
    raw=subprocess.check_output(cmd)
    return np.frombuffer(raw,'<f4').reshape(-1,2)

def strip(y,f,length):
    # 7 frames between consecutive centers with equal bleed at each edge.
    edges=np.rint((np.arange(length+1)-length*.5)*21.*RATE/(length*FPS)+f*r.SAMPLES).astype('i4')
    power=np.mean(np.square(y[edges[0]:edges[-1]]),axis=1)
    vals=np.maximum.reduceat(power,(edges-edges[0])[:-1])
    per=np.split(power,21)
    db=lambda x:round(float(10.*np.log10(max(1.e-11,x))),2)
    return np.sqrt(vals),[db(v.mean()) for v in per]

def accents(y,down,up):
    # A matched source can arrive exactly on its chosen trim but carry a
    # quiet mechanical pre-travel. Locate each local pressure accent too.
    # The window below includes all sounds present in this monitor band.
    pad=round(RATE*.001)
    bounds=[f*r.SAMPLES for f in (down,up)]
    start=bounds[0]-r.SAMPLES//2-pad
    end=bounds[1]+r.SAMPLES//2+pad
    power=np.mean(np.square(y[start:end]),axis=1)
    energy=np.convolve(power,np.full(pad*2+1,1./(pad*2+1)),mode='same')
    middle=float(np.median(energy[bounds[0]-start+360:bounds[1]-start-360]))
    result=[]
    for k in bounds:
        g=k-start
        x=energy[g-r.SAMPLES//2:g+r.SAMPLES//2]
        result.append(dict(
            offset_ms=round((int(x.argmax())-r.SAMPLES//2)*1000./RATE,3),
            above_interior_db=round(float(10.*np.log10(x.max()/max(middle,1.e-14))),2)))
    return result

def board(name):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',name):raise ValueError(name)
    film=D/'out'/'masters'/(name+'.mp4')
    if not film.exists():film=D/'prev'/(name+'.mp4')
    dest=D/'prev'/(name+'-review')
    recipe=r.read(film.with_suffix('.json'))
    sha=r.digest(film)
    if sha!=recipe['sha256']:raise ValueError('Contact cut changed.')
    index=recipe.get('mix') or recipe.get('score')
    cuehash=index['cues_sha256']
    cuefile=D/'prev'/f'{name}-cues.json' if 'mix' in recipe else D/'out'/index['cues']
    if cuehash!=r.digest(cuefile):raise ValueError('Cue file changed.')
    source=r.read(cuefile)
    matched={v['action']:v for v in r.read(dest/'source-matches.json')}
    y=listen(film)
    images=Image.open(dest/'contacts.png').convert('RGB')
    if images.size!=(1368,688):raise ValueError('Unexpected contact sheet dimensions.')
    group={}
    for i,(tag,key,seconds) in enumerate(zip(LABELS,KEYS,(PRESS,EXPORT,OPEN,CHOOSE))):
        f=round(seconds*FPS)
        trigger=next(c for c in source if c['frame']==f and c['file']=='mouseclick1.ogg')
        up=next(c for c in source if f<c['frame']<f+8 and c['file']=='mouserelease1.ogg')
        if trigger['action']!=key:raise ValueError('Unexpected click.')
        peak,levels=strip(y,f,822)
        group[tag]=dict(down=f,up=up['frame'],evidence=matched[key],shapes=peak,band_dbfs=levels,
                        local_accents=accents(y,f,up['frame']))
    g=max(float(v['shapes'].max()) for v in group.values())
    dst=Image.new('RGB',(888,1358),'#10141E')
    draw=ImageDraw.Draw(dst)
    dark='#656D81';muted='#B5BDD0';ink='#F6F7FF';wave='#C5D8FE';pole='#FF8465';release='#B0EF91'
    small=face(14);body=face(17,485);heading=face(29,660)
    draw.text((32,23),'The lineup',font=heading,fill=ink)
    draw.text((855,27),'60 fps   /   48 kHz   /   800 samples per frame',font=body,fill=muted,anchor='ra')
    draw.text((33,66),'Each picture sits above its time in the sound. The outer pictures are seven frames from the click.',font=body,fill=muted)
    for j,(tag,d) in enumerate(group.items()):
        start=110+j*292
        f=d['down'];up=d['up'];n=d['evidence']
        draw.text((33,start),tag,font=body,fill=ink)
        desc='Frame '+str(f)+'    ·    '+format(f/FPS,'.3f')+' s'
        draw.text((855,start),desc,font=body,fill=muted,anchor='ra')
        for k in range(3):
            x0=274*(k+1);y0=172*j
            dst.paste(images.crop((x0,y0,x0+272,y0+153)),(34+k*274,start+29))
        cy=start+222
        for tick in range(-10,11):
            x=444+round(tick*822/21)
            draw.line((x,cy-29,x,cy+29),fill='#242D3E')
        track=d.pop('shapes')
        for col,a0 in enumerate(track):
            h=round(31.*float(a0)/g)
            draw.line((33+col,cy-h,33+col,cy+h),fill=wave)
        for k,label,hue in [(0,'Down',pole),(up-f,'Up',release)]:
            x=444+round(k*822/21)
            draw.line((x,cy-36,x,cy+33),fill=hue,width=2)
            draw.text((x,cy+34),label,font=small,fill=hue,anchor='ma')
        if n['evidence']=='match':
            line='Source match   '+format(n['delay_ms'],'+.3f')+' ms'
        else:line='Source check   '+n['evidence']
        draw.text((33,cy+34),line,font=small,fill=muted)
        draw.text((855,cy+34),f'Release at frame {up}',font=small,fill=muted,anchor='ra')
    draw.line((33,1292,855,1292),fill=dark)
    draw.text((33,1307),'Peak envelope in the decoded stereo mix, filtered to 1.8–9.9 kHz. All four use the same scale.',font=body,fill=muted)
    dst.save(dest/'presses.png')
    r.dump(dest/'presses.json',dict(file=film.name,sha256=sha,source=cuehash,contacts=group,
        description='Filtered stereo power, 21 adjacent frame durations centered on contact. Values in dBFS. '
        'Each local accent is the maximum two-millisecond RMS in the frame about the control. '
        'This measures the entire mix, separately from the isolated source match.'))
    return group
if __name__=='__main__':board(sys.argv[1])

