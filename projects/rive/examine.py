"""Private measurements of official editor reference assets and artist tempo."""
from desk import *
from PIL import Image, ImageDraw
import numpy as np
from scipy import signal
def screenshots():
    from PIL import ImageFont
    font=ImageFont.truetype(str(A/'Inter.ttf'),16)
    for f in R.glob('*.gif'):
        im=Image.open(f)
        step=im.n_frames
        width=min(640,im.width)
        height=round(im.height*width/im.width)
        sheet=Image.new('RGB',(width*2+9,(height+24)*3+6),'#172023')
        draw=ImageDraw.Draw(sheet)
        for j,q in enumerate([.03,.22,.46,.58,.76,.93]):
            im.seek(int(q*step))
            rgb=im.convert('RGB')
            x=3+(j%2)*(width+3);y=2+(j//2)*(height+24)
            sheet.paste(rgb.resize((width,height),Image.Resampling.LANCZOS),(x,y))
            draw.text((x+4,y+height+2),f.name+' #'+str(int(q*step)),font=font,fill='#98dab7')
            if j==3:rgb.save(R/f'{f.stem}-state.png')
        sheet.save(R/f'{f.stem}-motion.jpg',quality=92,subsampling=0)
        print(f.name,im.size,step,flush=True)
def groove():
    source=np.load(M/'d12.npz')
    bass,dry,total,att=[source[k] for k in source]
    fps=200
    bpm=166
    st=np.arange(len(bass))/fps
    c=np.exp(2j*np.pi*st*bpm/60)
    pos=np.angle(np.dot(c,att))/np.pi*.5
    onset=pos*60/bpm
    print('Phase relative to 166',pos,onset)
    print('starts', [(round(t/fps,3),round(att[t],2)) for t in signal.find_peaks(att[:fps*8],height=1,distance=14)[0]][:20])
    def pick(ar,t=0,bars=8):
        i=int(t*fps); j=min(len(ar),int((t+bars*240/bpm)*fps))
        return ar[i:j]
    lines=[]
    beat=60/bpm
    for index in range(0,156):
        t=index*4*beat
        m=pick(c,t,1);vals=pick(att,t,1)
        if not len(vals):continue
        row=f'{index:3d} {t:7.3f} {np.angle(m@vals)/(2*np.pi)*beat*1000:+4.0f} '
        for arr,ref in [(bass,.23),(dry,.05),(total,.22),(att,3.8)]:
            v=pick(arr,t,1)
            g=np.array([np.max(cell) if cell.size else 0 for cell in np.array_split(v,16)])
            row+=''.join('  .,;i+*#@'[j] for j in np.clip(np.round(g/ref*9),0,9).astype(int))+' '
        lines.append(row)
    (N/'groove.txt').write_text('\n'.join(lines),encoding='utf-8')
if __name__=='__main__':screenshots();groove()
