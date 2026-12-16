"""One-to-one off-axis comparisons of six materials before and after the
interpolation correction. Main geometry and optics are shared exactly.
"""
from treatment import *
import cv2 as cv
cv.setNumThreads(2)
TESTS=[
    ('Sensor',17,(0,371)),
    ('Microphone',81,(1011,451)),
    ('Street',337,(601,295)),
    ('Stem',430,STEM),
    ('White rim',1835,(906,311)),
    ('Grille',1835,(1057,124)),
    ('Stem release',1916,(72,847)),
    ('Seat',2342,(1010,291)),
]
def run(folder):
    lab=Lab()
    w,h=lab.lens.size
    out=Image.new('RGB',(3*(w+6)+6,len(TESTS)*(h+25)+6),(12,13,16))
    pen=ImageDraw.Draw(out)
    ref=[]
    for col in [0,1]:
        if col:lab.use_centroid()
        for row,(label,k,origin) in enumerate(TESTS):
            budget(HERE)
            a=lab.exposed(k,origin)
            g=cv.cvtColor(a,cv.COLOR_RGB2GRAY)
            hi=cv.subtract(g,cv.medianBlur(g,3))
            if not col:ref.append(a)
            x=6+col*(w+6);y=6+row*(h+25)
            mode='centroid' if col else 'center'
            out.paste(Image.fromarray(a),(x,y))
            pen.text((x+1,y+h+3),f'{label}    f{k}     {mode}    {(hi>31).sum()}    {hi.max()}',fill=(207,210,215))
            if col:
                x+=w+6
                raw=cv.absdiff(a,ref[row])
                peak=int(raw.max())
                diff=np.minimum(255,raw.astype(np.uint16)*6).astype('u1')
                out.paste(Image.fromarray(diff),(x,y))
                pen.text((x+1,y+h+3),f'Absolute difference ×6        peak {peak}',fill=(207,210,215))
    out.save(folder/'profile.png',compress_level=2)
if __name__=='__main__':run(HERE/'cone-h')
