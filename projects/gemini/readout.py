"""What reaches the phone after the picture has been encoded?"""
import math,re,json,sys
import reels as r
from reels import D,guard
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from PIL import Image,ImageDraw
def read(movie):
    """Use blocking.py's exact glyph outlines. A frame index starts at zero."""
    geometry=r.read(D/'cache/geometry.json')
    proof=D/'prev'/f'{movie}.mp4'
    if not proof.exists():proof=D/'out'/'masters'/f'{movie}.mp4'
    if not proof.exists():raise FileNotFoundError(movie)
    name=proof.stem
    dst=D/'prev'/(name+'-review');dst.mkdir(exist_ok=True)
    data={'file':proof.name,'sha256':r.digest(proof),'samples':{},'view_width_px':360,
          'description':'Grayscale range from the 8th to the 92nd percentile inside each drawn field.'}
    records=geometry['frames']
    samples=[(rec['frame'],label,rec.get('boxes')) for label,rec in records.items()]
    samples.extend((rec['frame'],label,None) for label,rec in geometry['clicks'].items())
    frames=sorted(samples)
    board=Image.new('RGB',(3*360+10,3*203+10),(51,56,62))
    # Inspect the actual compressed images at the size of a narrow tile.
    possibilities=(558,1043,1082,1311,1716,1793,2231,2447,2659)
    sample_idx={i:(j,label,positions) for j,(i,label,positions) in enumerate(frames)}
    data['thumbnail_candidates']=list(possibilities)
    thumb=Image.new('RGB',(3*288+10,3*181),(16,19,24))
    note=ImageDraw.Draw(thumb)
    cap=cv.VideoCapture(str(proof),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    try:
        cursor=0
        for f in sorted(set(possibilities)|set(sample_idx)):
            guard.budget(D)
            if f-cursor>72:cap.set(cv.CAP_PROP_POS_FRAMES,f)
            else:
                for _ in range(f-cursor):
                    if not cap.grab():raise RuntimeError('Missing picture')
            ok,x=cap.read()
            cursor=f+1
            if not ok or int(cap.get(cv.CAP_PROP_POS_FRAMES))!=f+1:raise RuntimeError('Unconfirmed frame index')
            if f in possibilities:
                j=possibilities.index(f);left=293*(j%3);top=181*(j//3)
                tile=cv.resize(x,(288,162),interpolation=cv.INTER_AREA)
                thumb.paste(Image.fromarray(tile[:,:,::-1]),(left,top))
                note.text((left+3,top+163),str(f),fill=(234,235,239))
            if f not in sample_idx:continue
            index,label,positions=sample_idx[f]
            pixel=cv.resize(x,(360,203),interpolation=cv.INTER_AREA)
            grid=cv.cvtColor(pixel,cv.COLOR_BGR2GRAY)
            board.paste(Image.fromarray(pixel[:,:,::-1]),(365*(index%3),208*(index//3)))
            values={'frame':f}
            if positions:
                scale=360/1920
                spans={}
                for field,(l,t,h,b) in positions.items():
                    cell=grid[math.floor(t*203/1080):math.ceil(b*203/1080),
                              math.floor(l*scale):math.ceil(h*scale)]
                    low,high=np.percentile(cell,(8,92))
                    spans[field]=round(float(high-low),1)
                values['tone_ranges']=spans
                values['smallest_range']=min(spans.values())
                values['smallest_projected_cap_px']=records[label]['smallest_cap_at_360px']
                print(label,f,values['smallest_projected_cap_px'],values['smallest_range'],flush=True)
            data['samples'][label]=values
    finally:
        cap.release()
    board.save(dst/'phone.png')
    thumb.save(dst/'thumbnails.png')
    r.dump(dst/'phone.json',data)
    return data
if __name__=='__main__':
    if len(sys.argv)!=2 or not re.fullmatch(r'[a-zA-Z0-9_-]+',sys.argv[1]):
        raise SystemExit('Pass the assembly or preview name.')
    read(sys.argv[1])
