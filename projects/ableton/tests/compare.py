"""Inspect specific times from multiple scored encodes on the same board.
--movie cache/splice.mp4@2576 means its first frame is frame 2576 of the film.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paths import *
from clockwork import *
from PIL import Image,ImageDraw,ImageFont
import argparse

class Extract:
    def __init__(self,s):
        parts=s.rsplit('@',1)
        self.start=int(parts[1]) if len(parts)>1 else 0
        self.path=ROOT/parts[0]
        self.name=self.path.stem
        self.cap=cv.VideoCapture(str(self.path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        if not self.cap.isOpened():raise FileNotFoundError(self.path)
        self.fps=self.cap.get(cv.CAP_PROP_FPS)
        self.position=0
    def select(self,film_frame,width,area):
        guard.budget(ROOT)
        pos=round((film_frame-self.start)*self.fps/FPS)
        if pos<self.position or pos>self.position+150:
            self.cap.set(cv.CAP_PROP_POS_FRAMES,pos)
            self.position=pos
        while self.position<pos:
            if not self.cap.grab():raise RuntimeError('No frame '+str(film_frame))
            self.position+=1
        self.position+=1
        ok,raw=self.cap.read()
        if not ok:raise RuntimeError('No frame '+str(film_frame)+' at '+self.name)
        if area:
            x,y,w,h=area
            raw=raw[y:y+h,x:x+w]
        if width and width<raw.shape[1]:
            raw=cv.resize(raw,(width,round(raw.shape[0]*width/raw.shape[1])),interpolation=cv.INTER_AREA)
        return cv.cvtColor(raw,cv.COLOR_BGR2RGB)
    def close(self):self.cap.release()

def compare(movies,frames,width,cols,out,area=None):
    if not frames:return
    grids=[]
    for movie in movies:
        src=Extract(movie)
        grids.append((src.name,[src.select(i,width,area) for i in frames]))
        src.close()
    h,w=grids[0][1][0].shape[:2]
    cells_h=h+27
    gap=8
    block_h=cells_h*len(grids)+gap
    image=Image.new('RGB',(cols*(w+gap)+gap,ceil(len(frames)/cols)*block_h+gap),(21,22,22))
    draw=ImageDraw.Draw(image)
    font=ImageFont.truetype(str(A/'Jost500.ttf'),16)
    for k,(name,grid) in enumerate(grids):
        for j,(n,img) in enumerate(zip(frames,grid)):
            x=gap+j%cols*(w+gap);y=gap+j//cols*block_h+k*cells_h
            image.paste(Image.fromarray(img),(x,y))
            draw.text((x+1,y+h+2),name,font=font,fill=(245,244,238))
            draw.text((x+w-1,y+h+2),f'{n}    /   {n/(T*FPS):.2f}',font=font,anchor='ra',fill=(255,188,12))
    image.save(ROOT/out,quality=96,subsampling=0)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--movie',nargs='+',required=True)
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('-b',type=float,nargs='+')
    p.add_argument('--crop',type=int,nargs=4)
    p.add_argument('--size',type=int,default=360)
    p.add_argument('--cols',type=int,default=3)
    p.add_argument('--out',default='frames/compare.png')
    a=p.parse_args()
    compare(a.movie,a.frames or [round(b*T*FPS) for b in a.b],a.size,a.cols,a.out,a.crop)
