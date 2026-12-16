"""Measure the private extension and make paired reading samples of the decoded test."""
from answer import *
from PIL import Image,ImageDraw,ImageFont

PICKS=(2349,2363,2365,2367,2369,2372,2384,2390,2401,2407,
       2412,2429,2434,2440,2456,2464,2477,2485,2491,2498)
def decoder(path,w,h,start,end,effect=''):
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','1',
         '-i',str(path),'-map','0:v:0','-an','-threads','1','-filter_threads','1']
    if effect:cmd+=['-vf',effect]
    cmd+=['-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as stream:
        for i in range(start,end):
            px=stream.stdout.read(w*h*3)
            assert len(px)==w*h*3,(len(px),i)
            yield i,np.frombuffer(px,'u1').reshape(h,w,3)
        assert not stream.stdout.read(1) and not stream.wait()
def red_components(pic,cv2,threshold,minarea):
    rgb=pic.astype('i2')
    mask=((rgb[:,:,0]-rgb[:,:,2])>threshold).astype('u1')
    n,labels,st,center=cv2.connectedComponentsWithStats(mask,connectivity=8)
    return [tuple(map(int,v)) for v in st[1:] if v[4]>=minarea]

def proof_phone(path,start,end):
    cv2=cv()
    page=Image.new('RGB',(1324,1044),'#201F24')
    d=ImageDraw.Draw(page)
    face=ImageFont.truetype(str(A/'Mono.ttf'),14)
    d.text((14,8),'Approved and listening    /    320 px at 60 fps',font=face,fill=PAPER)
    failed={v:[] for v in (32,60,90)}
    for frame,pic in decoder(path,640,180,start,end):
        if frame in PICKS:
            k=PICKS.index(frame);col,row=divmod(k,10)
            x=14+col*658;y=40+row*100
            bass,hi=feed(frame)
            d.text((x,y),f'{frame}    Low {bass:.2f}    High {hi:.2f}',font=face,fill='#F9B47B')
            page.paste(Image.fromarray(pic[54:126]),(x,y+20))
            d.line((x+320,y+20,x+320,y+91),fill='#39393F')
        if 2349<=frame<2499:
            for t,frames in failed.items():
                boxes=red_components(pic[:,320:],cv2,t,4)
                if len(boxes)!=5:frames.append((frame,len(boxes)))
    page.save(EX/'phone-check.png')
    return failed

def proof_native(path,start,end):
    cv2=cv()
    size=460,234
    page=Image.new('RGB',(size[0]*3+28,(size[1]+26)*4+8),'#201F24')
    d=ImageDraw.Draw(page)
    fnt=ImageFont.truetype(str(A/'Mono.ttf'),15)
    picks=[2363,2366,2369,2384,2390,2407,2412,2440,2456,2477,2485,2489]
    fail=[]
    for frame,px in decoder(path,460,234,start,end,'crop=460:234:1030:396'):
        if frame in picks:
            k=picks.index(frame);row,col=divmod(k,3)
            x=7+col*467;y=4+row*260
            d.text((x,y),f'{frame}',font=fnt,fill='#F9B47B')
            page.paste(Image.fromarray(px),(x,y+21))
        if 2349<=frame<2499:
            rects=red_components(px,cv2,60,22)
            if len(rects)!=5:fail.append([frame,len(rects)])
    page.save(EX/'native-check.png')
    return fail

def min_clearances():
    # Project actual contours at double native resolution and compare rows.
    pixels=np.empty((400,1000,4),'u1')
    buf=sk.Surface.MakeRasterDirect(sk.ImageInfo.Make(1000,400,
            sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType),pixels,4000)
    canvas=buf.getCanvas()
    canvas.scale(2,2)
    canvas.translate(-1010,-406)
    minima={}
    marks=[]
    def record(label,v,frame):
        if label not in minima or v<minima[label][0]:minima[label]=[round(float(v),3),frame]
    for f in range(2364,2489):
        line,parts0,yt,yb=source()
        x,y,z,x0,x1,a=basis(f)
        parts,dx,arcs=double(f)
        cols=[]
        for key in ('front','left','right','tail'):
            canvas.clear(sk.ColorBLACK)
            fill(canvas,mapxy(parts[key],x,y,z),WHITE)
            seen=pixels[:,:,0]>119
            assert np.any(seen)
            cols.append((seen.any(axis=1),seen.argmax(axis=1),999-np.argmax(seen[:,::-1],axis=1)))
        for i,key in enumerate(('dot to r','r to i','i to v')):
            has0,l0,r0=cols[i];has1,l1,r1=cols[i+1]
            record(key,(l1[has0&has1]-r0[has0&has1]-1).min()*.5,f)
        record('i to tittle',z*(bounds(parts['right'])[1]-bounds(parts['mark'])[3]),f)
        record('i waist',z*(arcs[1][12,0]-arcs[1][30,0]),f)
        u=window(f)
        bass,high=notes(f)
        shift=z*(dx+u*(3+11*notes(f-.60)[0]-4*high))
        w=u*z*(5+7*notes(f-1.6)[0]+3*notes(f-1.6)[1])
        left=line.left+x0-shift-2*w
        right=line.right+x1+shift+.56*w
        record('side margin',min(left,1920-right),f)
        mark=mapxy(parts['mark'],x,y,z)
        ref=mapxy(parts0[14],x,y,z)
        dy=bounds(mark)[1]-bounds(ref)[1]
        assert abs(dy)<.005
        marks.append(dict(frame=f,low=round(feed(f)[0],4),high=round(feed(f)[1],4),
                           advance_change_px=round(2*dx*z,3),tittle_delta_y=dy,
                           waist_px=round(z*(arcs[1][12,0]-arcs[1][30,0]),3)))
    save(EX/'geometry.json',dict(units='native pixels',minima=minima,marks=marks))
    assert all(v[0]>0 for v in minima.values())
    return minima

def review(phone,native,start,end):
    fields=dict(phone_component_exceptions=proof_phone(phone,start,end),
                native_component_exceptions=proof_native(native,start,end),
                minima=min_clearances())
    print('Decoded phone components',[(k,len(v)) for k,v in fields['phone_component_exceptions'].items()])
    print('Native component exceptions',fields['native_component_exceptions'])
    print('Clearances',fields['minima'])
    return fields
