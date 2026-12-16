"""Read the same 18 contacts in picture and sound at the working shutter."""
from receipt import *
from cuecheck import decoded
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import soundfile as sf
from sound import trim,R
import argparse

W,H=256,144
INK=(27,28,33)
TONES=['#4067e3','#c641a8','#db6629']
TAG=['Hesitation','On the button','Full stops','Bullets','Right to the point','On the i']
KEYS=[['Eb4','Bb4','Db5']]*3+[['Eb4','Bb4','Eb5']]*2+[['Bb3','F4','Pen']]
def title(n,medium=False):
    return ImageFont.truetype(str(ROOT.parent/'assets'/('Semibold.ttf'if medium else 'Text.ttf')),n)
def windows(entry):
    x,y=entry['xy']
    return max(0,min(1920-W,round(x)-W//2)),max(0,min(1080-H,round(y)-H//2))
def energy(track,entry):
    # Four frames before the visible event and six afterwards, on one common scale.
    k=round(entry['at_frame']*800)
    y=track[k-3200:k+4800]
    return np.sqrt(np.mean(y.reshape(200,40,2)**2,axis=(1,2)))
def panel(o):
    record=jsonread(V/(o.key+'-contacts.json'))
    assert digest(V/(o.key+'-cues.json'))==record['cues_sha256']
    stamps=[q for q in record['events']if 'release'not in q['name']]
    assert len(stamps)==18
    film=V/(o.key+('.mp4' if o.movie else '.m4a'))
    sound=decoded(film)
    if o.movie:
        from smalltype import decoded as still
    else:
        from blurstudy import Detail
        from movie import shutter
        scene=Detail(W)
    out=Image.new('RGB',(3*(W+4)+24,6*(H+78)+18),(240,241,245))
    d=ImageDraw.Draw(out)
    info=[]
    for j,item in enumerate(stamps):
        budget(ROOT)
        row,i=divmod(j,3)
        f=item['frame']
        x,y=windows(item)
        if o.movie:
            plate=still(film,f).crop((x,y,x+W,y+H))
        else:
            assert scene.zone(x+W//2,y+H//2)==(x,y,W,H)
            plate=Image.frombytes('RGB',(W,H),scene.expose(shutter(f)))
        px=14+i*(W+4)
        top=31+row*(H+78)
        if i==0:d.text((px,top-24),TAG[row],fill=INK,font=title(15,True))
        out.paste(plate,(px,top))
        hue=TONES[i]
        start=px+28
        bottom=top+H+29
        rms=energy(sound,item)
        for k,r in enumerate(rms):
            n=int(min(25,42.*r))
            d.line((start+k,bottom-n,start+k,bottom),fill=hue)
        for k in range(0,200,20):
            d.line((start+k,bottom+(1 if k!=80 else -25),start+k,bottom+3),fill=INK)
        d.text((px+6,bottom+3),f'F{item["at_frame"]:g}',fill=INK,font=title(12))
        d.text((px+W-8,bottom+3),KEYS[row][i],fill=hue,anchor='ra',font=title(12,True))
        info.append(dict(name=item['name'],frame=f,at_frame=item['at_frame'],box=[x,y,W,H],
            expected=KEYS[row][i],rms_per_frame=[round(float(np.sqrt(np.mean(q**2))),4)for q in rms.reshape(10,20)]))
    path=V/(o.key+'-punctuation')
    out.save(path.with_suffix('.png'))
    # Audition the groups without changing the level or spacing inside them.
    sections=[(.68,1.56),(14.91,15.78),(17.829,18.442),(20.829,21.442),(23.079,23.692),
              (28.968,30.366),(35.512,36.963),(40.197,42.514)]
    mix=[]
    for a,b in sections:
        if mix:mix.append(np.zeros((int(.175*R),2),'f4'))
        mix.append(trim(sound[round(a*R):round(b*R)].copy(),.012,.025))
    sf.write(C/(o.key+'-phrases.wav'),np.vstack(mix),R,subtype='PCM_24')
    save(path.with_suffix('.json'),dict(source_sha256=digest(film),source=film.name,rows=info,
        note='Each tile covers the nearest whole exposure. Plots show stereo RMS over ten frames of decoded sound, four before each picture contact. The vertical line marks the camera contact. Pitches are compositional targets. The last row shows the recorded synth peaks near B flat 3 (234 Hz) and F4 (352 Hz), then the pen closing one frame before the third mark settles. The three widely spaced full stops are excerpted individually in the local listening copy.',
        pictures='decoded'if o.movie else 'direct 1920 x 1080 sensor crops',selections_s=sections))
    print(path,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='master-a')
    p.add_argument('--movie',action='store_true')
    panel(p.parse_args())

