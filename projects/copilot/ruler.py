"""Probe letter margins through the zoom on line 23, without changing the edit."""
from fit import *
from covers import summary

def transient(q,style):
    if not style:return register.proof_camera(q)
    r=ramp(q,-170.,-35.)
    p=pulse(q,1.,3.8)
    review=ease(q,-229.,-157.,2.16)*(1.-ease(q,-134.,-65.,1.95))
    wide=1.028+.017*r+.004*p
    unit,axis,offset={1:(.39,38.,38.),2:(.426,110.,48.),3:(.442,158.,50.)}[style]
    z=wide+unit*review
    # Carry line 23 into the closer view by locking the gutter to the gate.
    cx=axis+(960.+9.*r-axis)*wide/z
    return view(cx,540.-5.*r+2.*p+offset*review,z)

def ruler(k,lens):
    base=540.-.24*ROW
    left=project(word('23',222.,base,97.,align=1.),lens)
    x,w=caret(BOTTOM,'6')
    w=width('12',Z)
    delta=project(word('12',x+116.,base+ROW,Z),lens)
    back=project(border(x+108.,base+ROW-72.,x+124.+w,base+ROW+75.),lens)
    b=project(border(34.,base-75.,389.,base+75.),lens)
    top=project(word('bottom',PAD,base,Z),lens)
    arrow=project(border(316.-132.*.93*.5,base-62.,316.+132.*.93*.5,base+62.),lens)
    scale=390./1920.
    return dict(
        frame=k,number_left=float(left[:,0].min()*scale),number_right=float(left[:,0].max()*scale),
        badge=float(b[:,0].min()*scale),proposal=float((1920.-back[:,0].max())*scale),
        arrow=float(arrow[:,0].min()*scale),ink=float(np.ptp(delta[:,1])*scale),
        next_x=float(np.mean(delta[:,0])*scale),bottom_x=float(top[:,0].min()*scale))

def flat(lens):
    c1,c2,_=lens['aim']
    w,h=390,219
    surface=sk.Surface(w*2,h*2)
    c=surface.getCanvas()
    z=lens['extent'][1]
    c.translate(w,h)
    c.scale(z*w*2/1920.,z*h*2/1080.)
    c.translate(-c1,-c2)
    compose(c,row=BOTTOM+.24,top='12',bottom='6',mode='review',hot=BOTTOM,insert=1.,hint=1.)
    img=surface.makeImageSnapshot().toarray()[:,:,[2,1,0]]
    return Image.fromarray(cv.resize(img,(w,h),interpolation=cv.INTER_AREA))

def test(styles=(0,1,2,3)):
    frames=[1351,1368,1398,1440,1450]
    table={}
    out=ROOT/'research'/'margin-b'
    out.mkdir(exist_ok=True,parents=True)
    sheet=Image.new('RGB',(len(styles)*396,len(frames)*234),(14,17,26))
    pen=ImageDraw.Draw(sheet)
    for idx,style in enumerate(styles):
        rows=[ruler(k,transient(k-register.PRESS,style)) for k in range(1318,1549)]
        table[str(style)]=rows
        print(style,flush=True)
        for label in ('number_left','badge','proposal','arrow','ink','next_x','bottom_x'):
            m=min(rows,key=lambda e:e[label])
            n=max(rows,key=lambda e:e[label])
            print(label,m['frame'],round(m[label],3),n['frame'],round(n[label],3),flush=True)
        for row,k in enumerate(frames):
            budget(ROOT)
            x,y=idx*396,row*234
            sheet.paste(flat(transient(k-register.PRESS,style)),(x,y))
            pen.text((x+3,y+219),f'{k}    {style}',(175,189,207))
    (out/'margin.json').write_text(json.dumps(table,indent=2),'utf8')
    sheet.save(out/'line23.png',compress_level=2)
if __name__=='__main__':
    test()
    summary(ROOT/'research/selection-b/frames',ROOT/'research/cover-b',384,'png')
