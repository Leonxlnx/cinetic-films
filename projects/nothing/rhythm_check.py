"""Review the observed timing of a complete movie without a second decode."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import json,csv
import numpy as np

def measure(samples,name):
    n=len(samples)//800
    # Match the center of the video sample to a centered interval and favor
    # the higher partials of the actual recording for attack inspection.
    x=np.mean(samples[:n*800,:],axis=1,dtype='float32')
    x=np.pad(x,(400,0),mode='edge')[:n*800]
    slope=np.diff(x,prepend=x[0])
    def rms(q):
        return 20.*np.log10(1.e-6+np.sqrt(np.mean(q.reshape(n,800)**2,axis=1)))
    data=np.stack((rms(x),rms(slope)),axis=1)
    np.savetxt(P/(name+'-level.csv'),data,header='mono_db,difference_db',comments='',delimiter=',',fmt='%.3f')

def render(name):
    motion=np.loadtxt(P/(name+'-delta.csv'),delimiter=',',skiprows=1)
    power=np.loadtxt(P/(name+'-level.csv'),delimiter=',',skiprows=1)
    if len(motion)!=2700 or len(power)<2700:return
    power=power[:2700]
    cues=json.loads((D/'cues.json').read_text(encoding='utf8'))
    edit=json.loads((D/'edit.json').read_text(encoding='utf8'))
    W=1920;H=969
    im=Image.new('RGB',(W,H),(15,19,28))
    p=ImageDraw.Draw(im)
    face=ImageFont.truetype(str(A/'InstrumentSans.ttf'),15)
    small=ImageFont.truetype(str(A/'InstrumentSans.ttf'),13)
    match=(203,224,255);mid=(133,163,208)
    bold=(248,156,103);white=(239,241,247)
    p.text((25,15),'Kiprill   /   decoded time and intensity',font=face,fill=white)
    for i,(tag,c) in enumerate([('Visible change',(89,157,255)),('Scene or feature',mid),
             ('Scored contact',bold),('Mono level',(183,221,255)),('Transient detail',(119,226,194))]):
        j=984+i*182
        p.line((j,25,j+18,25),fill=c,width=3)
        p.text((j+24,15),tag,font=face,fill=c)
    for row in range(3):
        start=row*900;stop=start+900;ytop=57+row*301
        xx=lambda frame:91+int(round(2*(frame-start)))
        for t in range(16):
            val=start+t*60
            i=xx(val)
            p.line((i,ytop+24,i,ytop+264),fill=(43,55,72))
            p.text((i-3,ytop+1),f'{val//60}s',font=small,fill=mid)
        for label,y in [('Frame',239),('Motion',110),('Audio',185),('Edit',36)]:
            p.text((21,ytop+y),label,font=small,fill=mid)
        for beat in np.arange(0.,2700.,28.125):
            if start<=beat<stop:
                weight=round(beat/28.125)%4
                p.line((xx(beat),ytop+135,xx(beat),ytop+(141 if weight else 151)),fill=mid)
        for y in [128,228]:
            p.line((91,ytop+y,1891,ytop+y),fill=(70,86,111))
        speed=np.clip(np.sqrt(motion[start:stop,1]/45.),0.,1.)
        force=np.clip((power[start:stop,0]+54.)/45.,0.,1.)
        air=np.clip((power[start:stop,1]+54.)/39.,0.,1.)
        for k,amount in enumerate(speed):
            x=xx(k+start)
            p.line((x,ytop+127,x,ytop+127-int(68.*amount)),fill=(64,149,244),width=2)
            p.line((x,ytop+227,x,ytop+227-int(71.*force[k])),fill=(139,184,218),width=2)
        p.line([(xx(i+start),ytop+227-int(72.*v)) for i,v in enumerate(air)],fill=(99,234,189))
        boundary=-1000
        for item in edit:
            f=item['frame']
            if f<start or f>=stop:continue
            x=xx(f)
            p.line((x,ytop+30,x,ytop+58),fill=mid)
            if x-boundary>56:
                p.text((x+3,ytop+32),str(f),font=small,fill=mid)
                boundary=x
        boundary=-1000
        for mark in cues:
            f=mark['frame']
            if f<start or f>=stop:continue
            x=xx(f)
            p.line((x,ytop+56,x,ytop+239),fill=(244,148,88))
            p.ellipse((x-3,ytop+232,x+3,ytop+238),fill=bold)
            offset=18 if x-boundary<39 else 0
            p.text((x-2,ytop+239+offset),str(f),font=small,fill=bold)
            if not offset:boundary=x
    im.save(P/(name+'-timing.png'))
    # Flag single-picture jumps around a cut separately from continuous action.
    y=motion[:,4];up=np.abs(np.diff(y))
    candidates=np.where((up[:-1]>18.)&(up[1:]>18.)&(np.abs(y[2:]-y[:-2])<10.))[0]+1
    return {'level_5th_95th':np.round(np.percentile(power[:,0],[5.,95.]),2).tolist(),
            'isolated_changes':candidates.tolist()}
