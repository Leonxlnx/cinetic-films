"""Private phone-width poses, coverage and contact tests for the two studies."""
from premise import *
from thread_pass import transfers,TRIPS,root_at,rails
from PIL import Image,ImageDraw,ImageFont
from collections import defaultdict

def raster(width):
    data=np.zeros((width*9//16,width,4),np.uint8)
    info=sk.ImageInfo.Make(width,width*9//16,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,data,width*4)
    c=surface.getCanvas();c.scale(width/W,width/W)
    return data,surface,c

def check_pass(q,groups,mat):
    data,s,c=mat
    c.clear(sk.ColorTRANSPARENT)
    transfers(c,q,groups)
    mask=cv2.extractChannel(data,3)>120
    for t in TRIPS:
        u0=(q-t.start)%N
        if u0>t.stop-t.start+7:continue
        for g in (t.first,t.last):
            # An intentional subpixel overlap at a physical weld is allowed.
            x,y,w=root_at(groups[g.position],g,t.side)
            xa,xb=round((x-w*.5-5)*.5),round((x+w*.5+5)*.5)
            ya,yb=round(y*.5-3),round(y*.5+4)
            mask[ya:yb,xa:xb]=False
    c.clear(sk.ColorTRANSPARENT)
    for b in groups:paint(c,b.trace(),b.motion.ink)
    words=cv2.extractChannel(data,3)>120
    fringe=words|mask
    x,y,w,h=cv2.boundingRect(fringe.astype(np.uint8))
    return int(np.count_nonzero(mask&words)),[2*x,2*y,1920-2*x-2*w,1080-2*y-2*h]

def check_tie(q,groups,mat,mode):
    from tie import underline,endpoints
    from full_word import show
    data,s,c=mat
    c.clear(sk.ColorTRANSPARENT)
    underline(c,q,groups,mode)
    mask=cv2.extractChannel(data,3)>120
    a,b,w,h=endpoints(groups,packet(q)[1],mode)
    for (x,y),z in ((a,w),(b,h)):
        xa,xb=round((x-z*.51-4)*.5),round((x+z*.51+4)*.5)
        ya,yb=round((y-.6*z)*.5-3),round((y+.66*z)*.5+3)
        mask[ya:yb,xa:xb]=False
    c.clear(sk.ColorTRANSPARENT)
    show(c,q,groups)
    words=cv2.extractChannel(data,3)>120
    x,y,w,h=cv2.boundingRect((words|mask).astype(np.uint8))
    return int(np.count_nonzero(mask&words)),[2*x,2*y,1920-2*x-2*w,1080-2*y-2*h]

def measure(poses):
    values=np.asarray(poses)
    # A phone-width, deliberately defocused comparison of the active area.
    # This measures changes in the image itself, not human perception.
    moving=np.roll(values,-2,axis=0)-np.roll(values,2,axis=0)
    response=np.mean(abs(moving),axis=(1,2))
    activity=np.mean(abs(moving)>13,axis=(1,2))*100
    def near(q):
        idx=[(q+i)%N for i in range(-5,6)]
        return dict(contact=q,mean=round(float(response[idx].mean()),2),
            area=round(float(activity[idx].mean()),2))
    return dict(mean_delta=round(float(response.mean()),3),mean_area=round(float(activity.mean()),2),
            softest=round(float(min(response)),2),contacts=[near(q)for q in HITS])

def proof(mesh=(OLD,LOOP,INKED),stem='routes'):
    check()
    w=320;h=180;K=63
    sequences=[[0,6,16,23,29,37,43],[50,58,66,79,86,99,111]]
    if stem=='ties':sequences=[[3,7,10,14,17,20,23],[79,82,84,86,88,90,92]]
    if stem=='tips':sequences=[[3,5,7,9,13,16,19],[79,82,84,86,88,90,92]]
    wanted=sum(sequences,[])
    store={}
    book={}
    study=raster(960)
    data,s,c=raster(960)
    for mode in mesh:
        positions=[];collisions=[];dist=[];gaps=[]
        for q in range(N):
            if q%37==0:guard.budget(EX,10)
            play(c,q,mode)
            sample=cv2.resize(data,(w,h),interpolation=cv2.INTER_AREA)
            rgb=cv2.cvtColor(sample,cv2.COLOR_BGRA2RGB)
            gray=cv2.cvtColor(sample,cv2.COLOR_BGRA2GRAY)
            # Four presented positions span 1/15 second. Soften over
            # 3 phone pixels before measuring the area of each change.
            plane=cv2.GaussianBlur(gray,(0,0),3.0)
            positions.append(plane.astype(np.float32))
            if q in wanted:store[mode,q]=Image.fromarray(rgb)
            if mode in (LOOP,INKED,*ALTS):
                groups=place_words(q,mode)
                bounds=[b.bounds()for b in groups]
                if mode==LOOP:
                    counts,d=check_pass(q,groups,study)
                    if counts:collisions.append([q,counts])
                    dist.append(d)
                elif mode in THREADS:
                    from full_word import contour
                    bounds=[box(contour(i,b,packet(q)[1]))for i,b in enumerate(groups)]
                    counts,d=check_tie(q,groups,study,mode)
                    if counts:collisions.append([q,counts])
                    dist.append(d)
                elif mode==PRESS:
                    from full_word import contour
                    bounds=[box(contour(i,b,packet(q)[1]))for i,b in enumerate(groups)]
                    dist.append([min(b[0]for b in bounds),min(b[1]for b in bounds),
                       W-max(b[2]for b in bounds),H-max(b[3]for b in bounds)])
                else:
                    bounds=[box(knead(b))for b in groups]
                    dist.append([min(b[0]for b in bounds),min(b[1]for b in bounds),
                       W-max(b[2]for b in bounds),H-max(b[3]for b in bounds)])
                for a,b in zip(bounds,bounds[1:]):gaps.append([b[0]-a[2],q])
        book[mode]=measure(positions)
        if mode in (LOOP,INKED,*ALTS):
            book[mode].update(collisions=collisions,minimum_margins=np.min(dist,axis=0).round(2).tolist(),
                minimum_gap=min(gaps))
        print(mode,book[mode],flush=True)
    (EX/(stem+'.json')).write_text(json.dumps(book,indent=2)+'\n','utf-8')
    for count,rows in enumerate(sequences):
        plate=Image.new('RGB',(K+(w+4)*len(mesh),32+(h+4)*len(rows)),(31,21,43))
        scripts=ImageDraw.Draw(plate)
        face=ImageFont.truetype(str(PROJECT/'assets'/'Onest.ttf'),14)
        pale=(246,241,247)
        for j,mode in enumerate(mesh):
            x=K+j*(w+4)
            scripts.text((x,8),mode,font=face,fill=pale)
            for i,q in enumerate(rows):
                y=32+i*(h+4)
                plate.paste(store[mode,q],(x,y))
                if not j:
                    scripts.text((6,y+72),str(LIVE+q),font=face,fill=pale)
                    scripts.text((6,y+93),'+'+str(q),font=face,fill=(229,187,94))
        plate.save(EX/(stem+str(count+1)+'.png'),compress_level=3)
    check()

if __name__=='__main__':
    name=sys.argv[1]if len(sys.argv)>1 else 'routes'
    mesh={'routes':(OLD,LOOP,INKED),'refine':(OLD,INKED,PRESS),'ties':(PRESS,SILK,FURL),'tips':(PRESS,SILK,TIP)}
    proof(mesh[name],name)
