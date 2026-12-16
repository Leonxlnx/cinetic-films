"""Alternative still compositions using the film's own camera and 3D assets.
These studies leave the approved animation alone. poster.py exports frame 102.
"""
from pathlib import Path
import math,json,argparse
from PIL import Image,ImageDraw,ImageFont
import render as r
from cinema import look
import poster
from paths import ROOT,C,F,A,np,guard

def center(camera,world,screen):
    # Displace a real camera parallel to its image plane. Pin one point on
    # the instrument while leaving all perspective and surface shading intact.
    view=look(camera.pos,camera.aim,math.radians(camera.roll)).astype('d')
    u,v,z,_=view@np.array([*world,1.])
    slope=-z*math.tan(math.radians(camera.fov*.5))/960.
    correction=view[0,:3]*(u-(screen[0]-960.)*slope)+view[1,:3]*(v-(540.-screen[1])*slope)
    camera.pos=tuple(np.array(camera.pos)+correction)
    camera.aim=tuple(np.array(camera.aim)+correction)
    return camera

def take(choice):
    if choice=='strike':
        b=1.081
        _,ex,s,objs=r.intro(b)
        camera=r.orbit((.0,.0,.061),2.46,-18.,24.,-7.6,58.,.021)
        camera=center(camera,(0.,0.,.042),(1483.,643.))
        layout=(102.,295.,1.142)
    elif choice=='powder':
        b=83.762
        _,ex,s,objs=r.symphony(b)
        camera=r.orbit((0.,0.,.032),3.52,-13.,78.,-8.,47.,.009)
        camera=center(camera,(0.,0.,.04),(1514.,514.))
        layout=(98.,379.,1.11)
    elif choice=='rings':
        b=62.116
        _,ex,s,objs=r.rings(b)
        camera=r.orbit((.0,.0,.119),5.04,-23.,39.,-11.,54.,.013)
        camera=center(camera,(0.,0.,.0),(1489.,600.))
        layout=(110.,257.,1.13)
    elif choice=='grains':
        b=89.738
        camera,ex,s,objs=r.result(b)
        camera=center(camera,camera.aim,(1171.,503.))
        layout=(112.,305.,1.13)
    elif choice=='return':
        b=1.384
        _,ex,s,objs=r.intro(b)
        camera=r.orbit((.0,.0,.09),2.76,-12.,20.,-3.,53.,.013)
        camera=center(camera,(0.,0.,.066),(1438.,723.))
        layout=(107.,202.,1.22)
    else:raise ValueError(choice)
    return b,(camera,ex,s,objs),layout

STUDIES=('strike','powder','rings','grains','return')
def render(s,choice,n):
    b,physical,(left,top,scale)=take(choice)
    s.start()
    for j in range(n):
        jitter=((j+.5)/n-.5,((j+1)*.618)%1.-.5) if n>1 else (0.,0.)
        s.sub(*physical,weight=1./n,jitter=jitter)
    phase=round(b*r.T*r.FPS)
    base=np.frombuffer(s.finish(phase),'u1').reshape(s.h,s.w,3)
    c=s.c
    c.save();c.translate(left,top);c.scale(scale,scale);c.translate(-122.,-259.)
    r.intro_title(c,3.54)
    c.restore()
    raw=np.frombuffer(s.finish(phase),'u1').reshape(s.h,s.w,3)
    mask=s.ui_data[:,:,3]>225
    contrast=np.abs(np.dot((raw[mask].astype('f')-base[mask]),np.array([.2126,.7152,.0722],'f')))
    metrics=dict(weak_pct=round(float(100.*np.mean(contrast<84.)),3),
                 p05=round(float(np.percentile(contrast,5)),2),median=round(float(np.median(contrast)),2))
    return Image.fromarray(raw),metrics

def board(movies,path,width):
    height=width*9//16
    cells_w=width+12;cells_h=height+44
    cols=2 if width>300 else 3
    page=Image.new('RGB',(12+cells_w*cols,12+cells_h*math.ceil(len(movies)/cols)),(24,24,24))
    brush=ImageDraw.Draw(page)
    font=ImageFont.truetype(str(A/'Jost500.ttf'),17 if width>300 else 15)
    for k,(label,image) in enumerate(movies):
        x=12+cells_w*(k%cols);y=12+cells_h*(k//cols)
        page.paste(image.resize((width,height),Image.Resampling.LANCZOS),(x,y))
        brush.text((x+1,y+height+6),label,font=font,fill=(245,214,129))
    page.save(path,quality=96,subsampling=0)
def main():
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='cache/candidate.mp4')
    args.add_argument('--part',action='store_true',help='Use the approved opening segment during assembly')
    args.add_argument('--width',type=int,default=1920,choices=[768,864,960,1920])
    args.add_argument('--samples',type=int,default=8)
    args.add_argument('--choice',choices=STUDIES)
    args.add_argument('--out',default='frames/cover-test.jpg')
    opts=args.parse_args()
    if not 1<=opts.samples<=40:args.error('Select 1 to 40 exposures')
    path=C/'master'/'part01.mp4' if opts.part else ROOT/opts.movie
    out=(ROOT/opts.out).resolve()
    if not out.is_relative_to(ROOT) or out.suffix.lower() not in ('.jpg','.jpeg'):args.error('Use a project JPEG')
    views=[];notes={}
    if not opts.choice:
        for i,img in poster.selected(path,[poster.DEFAULT]):
            views.append((f'Frame {i}',img))
    scene=r.Studio(opts.width,1)
    r.prepare_stage(scene);r.prepare_resonator(scene)
    choices=[opts.choice] if opts.choice else STUDIES
    for name in choices:
        guard.budget(ROOT)
        image,record=render(scene,name,opts.samples)
        views.append((name.title(),image))
        notes[name]=record
        print(name,record,flush=True)
    if opts.choice:
        views[0][1].save(out,quality=98,subsampling=0,optimize=True)
    else:
        board(views,F/'cover-comparison.jpg',432)
        board(views,F/'cover-thumbnails.jpg',192)
        (C/'cover-comparison.json').write_text(json.dumps(notes,indent=2),encoding='utf8')
if __name__=='__main__':main()

