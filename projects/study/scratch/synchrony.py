"""Sight and sound strips for the final creative review.

A black tick gives the picture frame's center. The fine grey ticks are
one picture apart. The blue strip shows the shaped, isolated sound.
The black strip underneath shows the complete decoded AAC mix.
"""
from pathlib import Path
import sys,math,json
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import tones as score
from contacts import DETAIL,attack,title,picture,ms
import numpy as np
from PIL import Image,ImageFont,ImageDraw
D=WORK/'scratch'
MARKS=(0,210,354,432,731,902,1068,1182,1434,1660,1842,1943,2160,2388,2688)
PEN=(0,106,212)
BLACK=(20,21,23)
BG=(249,249,249)
W=276;H=155
R=10*800
SHEET_H=H+88
title_font=ImageFont.truetype(str(WORK.parent/'assets/Semibold.ttf'),13)
face_font=ImageFont.truetype(str(WORK.parent/'assets/Text.ttf'),12)
small_font=ImageFont.truetype(str(WORK.parent/'assets/Text.ttf'),10)
def placed(draw,x,y,value,ink=BLACK,font=face_font,end=False):
    draw.text((x,y),value,font=font,fill=ink,anchor='ra' if end else 'la')
def track(draw,x,y,width,wave,ink):
    # Per-tile reference scaling makes the dry waveform easy to read.
    high=np.max(abs(wave),axis=1)
    peak=max(.001,high.max())
    limits=np.round(np.linspace(0,len(high),width+1)).astype(int)
    blocks=np.array([max(high[l:r]) for l,r in zip(limits[:-1],limits[1:])])
    heights=np.round(10.*(blocks/peak)**.727).astype(int)
    for k,h in enumerate(heights):
        if h:draw.line((x+k,y-h,x+k,y+h),fill=ink)
def cut(buffer,j):
    begin=j-R;end=j+R
    clear=np.zeros((2*R,2),'f')
    a=max(0,begin)
    b=min(len(buffer),end)
    if a<b:clear[a-begin:b-begin]=buffer[a:b]
    return clear
def classify(row):
    if title(row)=='gesture':return 'gesture'
    if 'bridge' in row:return str(round(row['speed']*score.HIT/score.ROOT))+'×'
    return 'contact'
def proof(index,edition='theorem-f-watch'):
    folder=D/'sight';folder.mkdir(exist_ok=True)
    lo,hi=MARKS[index:index+2]
    base=D/(edition+'.mp4')
    if edition=='theorem-f-watch':
        rows=json.loads((D/'audio-c/f/cues.json').read_text())
        for row in rows:
            if row['recording']=='bar' and row['action']!='Low fifth':row['bridge']=score.WOOD_BRIDGE
    else:
        rows=json.loads((D/edition/'sound/cues.json').read_text())
    selected=[r for r in rows if lo<=r['frame']<hi]
    anchor=picture()
    first=max(0,min(r['frame'] for r in selected)-10)
    last=min(max(r['frame'] for r in selected)+11,2688)
    if last-first>300:raise ValueError((first,last))
    program=score.decode(base,first/60.,(last-first)/60.)
    frames=sorted({r['frame'] for r in selected})
    camera=cv.VideoCapture(str(base),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    if not camera.isOpened():raise IOError('Movie cannot open')
    camera.set(cv.CAP_PROP_POS_FRAMES,frames[0])
    stills={}
    for i in range(frames[0],frames[-1]+1):
        if not camera.grab():raise ValueError(i)
        if i not in frames:continue
        ok,img=camera.retrieve()
        if not ok:raise ValueError(i)
        stills[i]=Image.fromarray(cv.resize(img,(W,H),interpolation=cv.INTER_AREA)[:,:,::-1])
    camera.release()
    cols=4
    rowsn=(len(selected)+cols-1)//cols
    board=Image.new('RGB',(cols*(W+5)+5,rowsn*(SHEET_H+5)+5),(216,216,216))
    draw=ImageDraw.Draw(board)
    for j,row in enumerate(selected):
        i=row['frame']
        t=i*800
        x=5+(W+5)*(j%cols)
        y=5+(SHEET_H+5)*(j//cols)
        draw.rectangle((x,y,x+W-1,y+SHEET_H-1),fill=BG)
        board.paste(stills[i],(x,y))
        r,p=score.sample(**{k:row[k] for k in DETAIL if k in row})
        if p!=row['attack_sample']-row['start_sample']:raise ValueError(row)
        v=attack(r,p)
        peak=v['relative_samples']['peak']+row['attack_sample']
        ref=anchor(row)
        context=classify(row)
        if ref is not None:
            err=ms(peak-ref[0]*48000)
            label=f'{err:+.2f} ms vs image'
        elif context=='gesture':label='continuous'
        else:
            err=ms(peak-row['attack_sample'])
            label=f'{err:+.2f} ms vs cue'
        placed(draw,x+5,y+H+3,row['action'],font=title_font)
        placed(draw,x+W-5,y+H+4,f'{i:04}',PEN,title_font,True)
        placed(draw,x+5,y+H+20,context,PEN,small_font)
        placed(draw,x+W-5,y+H+20,label,BLACK if ref is not None else (109,109,109),small_font,True)
        mid=x+W//2
        for n in range(-10,11):
            a=round(mid+13*n)
            draw.line((a,y+H+37,a,y+H+83),fill=(191,191,191) if n%5==0 else (228,228,228))
        track(draw,x+8,y+H+48,W-16,cut(r,t-row['start_sample']),PEN)
        track(draw,x+8,y+H+73,W-16,cut(program,t-first*800),BLACK)
        draw.line((mid,y+H+33,mid,y+H+84),fill=(111,112,114))
        cue=round(mid+(row['attack_sample']-t)*13./800.)
        draw.polygon(((cue-3,y+H+32),(cue+3,y+H+32),(cue,y+H+36)),fill=PEN)
        if ref is not None:
            image=round(mid+(ref[0]*48000-t)*13./800.)
            draw.line((image,y+H+35,image,y+H+83),fill=(246,114,52))
    dest=folder/f'{edition}-{index:02}.png'
    board.save(dest)
    print(index,f'{lo/60:.3f}',f'{hi/60:.3f}',len(selected))
if __name__=='__main__':proof(int(sys.argv[1]),*(sys.argv[2:]))
