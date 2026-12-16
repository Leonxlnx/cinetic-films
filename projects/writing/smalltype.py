"""Inspect the actual small lettering at phone scale before or after encoding."""
from inputs import *
from receipt import save
from PIL import Image,ImageDraw
import numpy as np
import cv2 as cv
import subprocess as sp
import argparse
cv.setNumThreads(1)
BOXES={
    # Frame, crop on 1920 × 1080 design plane, number of visible letter pieces.
    'Right to the':(2220,(135,126,1785,490),11),
    'point.':(2220,(272,505,1648,975),7),
    'Writing Tools':(2534,(175,392,1745,651),14),
    'Apple Intelligence':(2534,(388,678,1532,825),18)
}
def decoded(path,frame):
    cmd=['ffmpeg','-v','error','-threads','1','-filter_threads','1','-nostdin',
        '-ss',str(frame/60.),'-i',str(path),'-an','-frames:v','1','-vf',
        'scale=1920:1080:in_color_matrix=bt709:out_range=full:flags=lanczos+accurate_rnd',
        '-pix_fmt','rgb24','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    assert len(raw)==1920*1080*3
    return Image.frombytes('RGB',(1920,1080),raw)

def count(a,threshold):
    # The darkest channel also sees the colored glyphs. The narrowest strokes
    # occupy an increasingly small fraction of a pixel after reduction.
    mask=np.min(a,axis=2)<threshold
    n,labels,stats,centers=cv.connectedComponentsWithStats(np.uint8(mask),connectivity=8)
    pieces=[item.tolist() for item in stats[1:]if item[4]>=2]
    inv=cv.connectedComponentsWithStats(np.uint8(~mask),connectivity=4)[2]
    enclosed=[item.tolist()for item in inv[1:] if item[0]>0 and item[1]>0 and item[2]+item[0]<mask.shape[1] and item[3]+item[1]<mask.shape[0]]
    return dict(pieces=len(pieces),enclosed=len(enclosed),ink_pixels=int(mask.sum()))

def contrast(a):
    s=a.astype('f4')/255.
    light=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
    lum=light@np.array([.2126,.7152,.0722])
    paper=np.percentile(lum,93)
    # Interior estimates on columns containing a substantial mark.
    dark=np.min(lum,axis=0)
    dark=dark[dark<.4]
    return np.percentile((paper+.05)/(dark+.05),[10,50,90]).tolist()

def inspect(o):
    frames=list(dict.fromkeys(val[0]for val in BOXES.values()))
    plates={}
    if o.movie:
        path=V/(o.movie+'.mp4')
        stamp=digest(path)
        for f in frames:
            budget(ROOT)
            plates[f]=decoded(path,f)
    else:
        import movie
        actor=movie.Film(960,2)
        stamp='960px direct render, locked edition'
        for f in frames:
            budget(ROOT)
            plates[f]=Image.frombytes('RGB',actor.sz,actor.expose(movie.shutter(f)))
    sheet=Image.new('RGB',(max(o.width)*2,(max(o.width)*9//16+19)*len(o.width)),(32,34,41))
    pen=ImageDraw.Draw(sheet)
    results={}
    for i,w in enumerate(o.width):
        data={}
        for j,(f,plate)in enumerate(plates.items()):
            h=round(w*9/16.)
            scaled=plate.resize((w,h),Image.Resampling.LANCZOS)
            pos=(j*max(o.width),(max(o.width)*9//16+19)*i)
            sheet.paste(scaled,pos)
            pen.text((pos[0]+4,pos[1]+h+1),f'{w}px     F{f}',fill=(244,244,249))
            for text,(event,box,expected)in BOXES.items():
                if f!=event:continue
                q=scaled.crop(tuple(round(x*w/1920.)for x in box))
                rgb=np.asarray(q)
                samples={str(t):count(rgb,t)for t in (116,142,164)}
                cn=contrast(rgb)
                data[text]=dict(nominal_pieces=expected,shape_samples=samples,contrast_deciles=cn)
                print(w,text,[p['pieces'] for p in samples.values()],[p['enclosed']for p in samples.values()],
                      'lower contrast',round(cn[0],2),flush=True)
        results[str(w)]=data
    target=V/((o.movie or 'locked')+'-phone')
    sheet.save(target.with_suffix('.png'))
    save(target.with_suffix('.json'),dict(source=stamp,widths=results,
            method='Downsampled frames inspected at three minimum-channel thresholds. Counts depend on antialiasing and the panel. Contrast percentiles use the darkest qualifying pixel in each column.'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--movie',default='')
    p.add_argument('--width',type=int,nargs='+',default=[390,360,320])
    inspect(p.parse_args())

