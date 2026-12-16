"""Artwork geometry at pickup, reverse stroke and release.

A trajectory is a set of coordinates, independent of the renderer. The two
raster studies compare alternative drawings at the same frozen position.
"""
from proofs import *
from replay import *
from scope import y709
from math import floor

TABLE=frequency_table()[0].astype('f8')

def contact_depth(t,j):
    x=162.5+j*5.
    load_value=load(t)
    angle=160.+position_at(t)*1600.
    distance=x-angle
    up,down,energy,detail=TABLE[j]
    profile=2.**(-(distance/TOUCH.radius)**2)
    focus,amplitude,breadth,offset=pressure_field(t)
    transit=2.**(-((x-focus)/breadth)**2)
    rise=load_value*(.09+.91*profile)+amplitude*transit
    height=(.18+.41*energy+.22*detail+.19*up)
    return max(.008,TOUCH.lift*rise*height+offset)

def oriented_y(x,a,b):
    # Vertical ordinate of the long lower edge of the projected tool-tip.
    return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])

def bracket(t,tx):
    item=camera(t)
    pl,z,pitch,roll,pivot=item
    on=overhead(t,tx,item)
    x=clamp(tx,256.,1664.)
    ty=245.7+5.*(1.-ramp(1927.,1936.,t))
    box=np.asarray([on(x+u,ty+v) for (u,v) in ((-92.,-28.8),(92.,-28.8),(92.,28.8),(-92.,28.8))])
    left,top=box.min(axis=0)
    right,bottom=box.max(axis=0)
    safe=min(left,top,W-right,H-bottom)
    low_l,low_r=box[3],box[2]
    pin=160.+1600.*position_at(t)
    high=overhead(t,pin,item)
    items=[high(pin+d,289.6) for d in (-12.,.0,12.)]
    for j in range(max(0,int((x-280.)/10.)),min(161,int((x-30.)/10.))):
        qx=160.+10.*j
        h=18. if j%10==0 else (12. if j%5==0 else 7.)
        tick=overhead(t,qx,item)
        items.append(tick(qx,307.6-h))
    gap=min(y-oriented_y(u,low_l,low_r) for u,y in items if left<=u<=right)
    return safe,gap,.5*(top+bottom),.5*(left+right)

def once(t):
    x,y=pointer(t)
    sx,sy=pointer_screen(t)
    safe,gap,tag_y,tag_x=bracket(t,x)
    v=position_at(t)
    px=160.+1600.*v
    high=overhead(t,px)
    tx,ty=high(px,289.6)
    weight=load(t)
    face=front_depth(t,px)
    grip=grab(t)
    vx,vy=movement(pointer_screen,t,1.)
    angle=int(floor(v*320.))
    margin=2.
    if weight>.01:
        reach=max(contact_depth(t,j) for j in range(angle-2,angle+3) if abs((j+.5)*5.-1600.*v)<5.35)
        margin=face-reach
    return [t,tx,ty,sx,sy,tag_x,tag_y,safe,gap,weight,grip,vx,vy,margin,face,clock_at(t)]

FIELDS=('frame','pin_x','pin_y','pointer_x','pointer_y','label_x','label_y','label_safety','ruler_gap',
        'load','capture','pointer_dx','pointer_dy','clearance','marker_depth','time')

def spans(data):
    q={}
    for i,k in enumerate(FIELDS):
        if i==0:continue
        hi=data[:,i].argmax()
        lo=data[:,i].argmin()
        q[k]=[float(round(v,3)) for v in (data[lo,i],data[lo,0],data[hi,i],data[hi,0])]
    return q

def plot(data,tag):
    graphic=Image.new('RGB',(1476,654),'#211F1F')
    draw=ImageDraw.Draw(graphic)
    font=face('mono',420,18)
    values=np.asarray(data)
    for at in (2063,DOWN,UP,RETURN,AGAIN):
        x=149.+(at-2040.)*4.85
        draw.line((int(x),30,int(x),624),fill='#585352')
        draw.text((int(x),9),str(at),font=font,fill='#D4CBC5',anchor='mt')
    for j,fields in enumerate(((1,3,5),(2,4,6),(7,8),(9,10),(11,12),(13,14))):
        section=values[:,fields]
        y=40+j*99
        a=min(.0,float(np.min(section)))
        b=max(1.,float(np.max(section)))
        draw.line((146,y+83,1410,y+83),fill='#343331')
        for k,pos in enumerate(fields):
            color=('#D97757','#FFF7DE','#95D7B3')[k]
            label=('pin','pointer','label')[k]+(' x' if j==0 else ' y') if j<2 else FIELDS[pos].replace('_',' ')
            draw.text((6,y+22*k),label,font=font,fill=color)
            coords=np.stack((149.+(values[:,0]-2040.)*4.85,y+83.-(section[:,k]-a)*(83./(b-a))),axis=1)
            draw.line([tuple(map(float,p)) for p in coords],fill=color,width=2)
            draw.text((1418,y),str(round(b,1)),fill='#A6968B',font=font)
            draw.text((1418,y+65),str(round(a,1)),fill='#A6968B',font=font)
    graphic.save('proof/'+tag+'-motion.png',compress_level=2)

def measure(tag):
    data=np.asarray([once(i) for i in np.arange(1936.,AGAIN+.1,.25)])
    np.savetxt('test/'+tag+'.csv',data,delimiter=',',header=','.join(FIELDS),fmt='%.5f')
    moving=spans(data[(data[:,0]>=DOWN)&(data[:,0]<=UP)])
    general=spans(data)
    print('All visible tags min / max',general['label_safety'],general['ruler_gap'])
    print('Held gesture',moving)
    estimates=[]
    for f in (PUNCH,hit(71),DOWN,2127,UP,RETURN,AGAIN):
        row=once(f)
        item=dict(frame=f,clock=stamp(clock_at(f)),x=round(row[3],2),y=round(row[4],2),
                  pin_x=round(row[1],2),pin_y=round(row[2],2),local_x=round(pointer(f)[0],2),
                  local_y=round(pointer(f)[1],2))
        estimates.append(item)
        if f in (PUNCH,RETURN):
            print('match',item)
            assert hypot(item['x']-item['local_x'],item['y']-item['local_y'])<.01
    plot(data[data[:,0]>=2040.],tag)
    exportjson('test/'+tag+'.json',dict(all=general,hold=moving,landmarks=estimates))

def mount(c,a,t,spatial):
    # Use the same sign, stage placement and field for both drawings.
    p=position_at(t)
    px=160.+1600.*p
    stroke=grab(t)
    item=camera(t)
    pl,z,pitch,roll,pivot=item
    c.world(PAPER_UI,shade=.0,grain=.002)
    if spatial:
        lifted_ticks(c,t,*item)
        signed(c,a,p,pl,zoom=z,pitch=pitch,roll=roll,pivot=pivot,focus=2400.,
            press=.0,height=TOUCH.lift,radius=TOUCH.radius,shine=px-31.,
            polish=.0,grip=stroke,enamel=TOUCH.enamel,pulse=TOUCH.pulse)
        a.ui(p,y=537.6,plane=pl,solo=1.,ruler=0.,pen=4.,drag=stroke)
    else:
        a.ui(p,y=537.6,plane=pl,drag=stroke)
    x=pl(px,289.6)[0]
    c.lens((1.,.0,x,6.9),spot=(x,Y,107.,697.),grain=.0017)
    return pl(px,537.6),c.image()

def plates(tag):
    c=Canvas(W)
    a=Spectrum(c)
    prints=[]
    regions=[]
    for f in (2097,2185):
        c.start(f)
        p,flat=mount(c,a,f,False)
        c.start(f)
        _,signed=mount(c,a,f,True)
        diff=abs(np.asarray(flat,dtype='i2')-np.asarray(signed,dtype='i2'))
        zoom=Image.fromarray(np.uint8(np.minimum(diff*8,255)))
        for img in (flat,signed,zoom):
            x,y=round(p[0]),round(p[1])
            prints.append(img.crop((x-202,y-155,x+202,y+155)))
        profile=[]
        for x in range(W//96):
            d=diff[:,x*96:(x+1)*96]
            profile.append(round(float(d.mean()),2))
        centre=diff[:,int(p[0])-42:int(p[0])+42]
        report=dict(frame=f,marker=list(p),high=float(np.quantile(diff,.999)),mean=round(float(diff.mean()),3),
                       tiers=profile,centre=[round(float(centre.mean()),2),int(np.quantile(centre,.99))])
        regions.append(report)
        print('same mount',report)
    make_grid(prints,3).save('proof/'+tag+'-mount.png',compress_level=2)
    exportjson('test/'+tag+'-mount.json',regions)
    c.gpu()
    c.release()

if __name__=='__main__':
    measure(sys.argv[1])
    if 'stills' in sys.argv:plates(sys.argv[1])

