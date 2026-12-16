"""Private phone-width read of the first four seconds, on the film clock.

Photograph the real decoder at 384 pixels and 60 Hz. Keep a contact
strip every tenth of a second and test the visible ink between ticks.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import numpy as np
from PIL import Image,ImageFont,ImageDraw
from build import emit
import subprocess,json

def sample(cut):
    # Read the original YUV frames rather than a second compression.
    graph=('scale=384:216:flags=area+accurate_rnd+full_chroma_int:'
           'in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24')
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin',
        '-threads','1','-filter_threads','1','-i',str(cut.target),
        '-frames:v','240','-an','-vf',graph,'-pix_fmt','rgb24',
        '-threads','1','-f','rawvideo','pipe:1']
    material=subprocess.check_output(cmd)
    data=np.frombuffer(material,np.uint8).reshape((240,216,384,3))
    # Audition the very same interval, including the beginning of Play.
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-y',
        '-threads','1','-filter_threads','1','-i',str(cut.target),
        '-vn','-threads','1','-af','atrim=start_sample=0:end_sample=192000',
        '-ar','24000','-c:a','pcm_s16le',str(P/'study'/(cut.name+'-opening.wav'))]
    subprocess.run(cmd,check=True)
    return data

def sheet(cut,data):
    # The left column covers 0 to 1.99 s. The right covers 2 to 3.99 s.
    out=Image.new('RGB',(928,1204),(27,19,32))
    script=ImageDraw.Draw(out)
    face=ImageFont.truetype(str(P/'assets'/'Onest.ttf'),13)
    for col in range(2):
        for j in range(20):
            k=col*120+j*6
            x=col*464+4
            y=j*60+4
            out.paste(Image.fromarray(data[k,80:136]),(x,y))
            script.text((x+392,y+10),str(k).rjust(3,'0'),font=face,fill=(229,218,250))
            script.text((x+392,y+27),f'{k/60:.1f} s',font=face,fill=(192,171,226))
    out.save(P/'proof'/(cut.name+'-mobile.png'),compress_level=3)

def metrics(frame,support):
    # Mask the line only. The final low stroke travels below the read.
    luma=cv2.cvtColor(frame,cv2.COLOR_RGB2GRAY)
    row=luma[90:126]
    if support=='plum':return row>109
    return row<157

def registration(data,source,through,ref,bg):
    guide=metrics(data[ref],bg)
    result=[]
    left=[];right=[]
    for i in range(source,through):
        current=metrics(data[i],bg)
        # Each visible letter must have ink within a physical display
        # pixel of its registered position. An accent is allowed to
        # change intensity. The second line dances to the kick.
        extent=cv2.dilate(current.astype(np.uint8),np.ones((3,3),np.uint8))
        cover=float((guide & extent).sum())/int(guide.sum())
        result.append((cover,i))
        h,v,w,d=cv2.boundingRect(current.astype(np.uint8))
        left.append(h)
        right.append(384-h-w)
    vals=min(result)
    return dict(first=source,last=through-1,frames=through-source,seconds=round((through-source)/60,4),
            guide=ref,worst_visible_fraction=round(vals[0],5),worst_frame=vals[1],
            below_point98=[i for v,i in result if v<.98],min_side_spaces=[min(left),min(right)])

def review(cut):
    guard.budget(P,10)
    data=sample(cut)
    sheet(cut,data)
    opening=[]
    plan=json.loads((P/'edit.json').read_text('utf-8-sig'))
    for line,ref,bg in zip(plan[:2],[59,185],['plum','paper']):
        opening.append(dict(line=line['line'],**registration(data,
            line['readable'],line['read_until'],ref,bg)))
    report=dict(method='Two full runs of decoded ink compared with a reference pose at phone size. '
        'For every reference ink pixel, is there still ink within one pixel? '
        'The kick deliberately displaces beat, so its score can briefly fall.',
        positions=240,fps=60,width=384,height=216,exposures=opening)
    emit(P/'proof'/(cut.name+'-mobile.json'),report)
    return opening

if __name__=='__main__':
    from build import CUTS
    print(review(CUTS[sys.argv[1]]))
