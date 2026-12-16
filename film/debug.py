from art import *
from work import chronos
RED=0xd82e35; GREEN=0x128049
def completed(c,x,y,progress,color1=GREEN,r=23,bad=False):
 p=progress
 if p<.01:return
 xf(c,x,y,p)
 disk(c,0,0,r,color1)
 icon(c,'cross' if bad else 'check',0,0,r*1.6,W,1,2.38)
 c.restore()
def spinner(c,b,x,y,z,i=BLUE,o=1):
 if o<.002:return
 c.save();c.translate(x,y);c.rotate(b*200)
 for j in range(12):
    line(c,0,-z,0,-.655*z,.18*z,i,(.12+.075*j)*o);c.rotate(30)
 c.restore()
def scene(c,b,st):
 # A real-time split view. Changing one line reverses the side illuminated.
 enter=e(b,37.68,40.35,1.95)
 extend=e(b,43.04,45.72,2.12)
 resolve=e(b,49.05,51.25,2.15)
 take=e(b,53.79,56.59,2.06)
 stage=extend-resolve
 press=bell(b,47.73,.195)
 x=mix(960,1360,enter)
 y=mix(540,521,enter)
 size=mix(419,362,enter)
 x=x+stage*1275-38*resolve
 x=mix(x,960,take)
 y=mix(y,487,take)
 size=mix(size,377,take)
 w=mix(1240,485,enter)+stage*90+24*resolve
 h=mix(830,419,enter)-8*resolve
 w=mix(w,1100,take);h=mix(h,628,take)
 cx=x
 cy=mix(mix(540,554,enter),540,take)
 g=enter*(1-take)
 rotY=147-120*e(b,33.12,38.94,1.76)-6*(b-37)
 lon=mix(rotY,13.4-1.6*(b-43),smooth(b,39.6,42.59))
 lon+=95*e(b,44,51.18,1.26)
 sunTheta=74-24*smooth(b,39.,42.6)+83*smooth(b,47.,51.92)-84*e(b,52.21,56.58)
 st.update(globe=(x,y,size,3.8),axis=(lon,34-6*sin((b-35)*.41),23-32*e(b,34,41,1.45)),sun=(34,sunTheta,1.,0),build=(1,1-smooth(b,47.4,48.33),0,1),crop=(cx,cy,w,h),corner=32*g)
 # Position the sample app's scrubber below Earth.
 if enter>.12 and b<56.6:
    progress=e(b,48.,51.,1.95)*(1-e(b,52.3,56.4))
    scrub(c,b,x,mix(cy+h-70,968,take),mix(470,708,take),progress,smooth(b,39.14,40.5),0)
 # The app-side of the frame.
 if b>54.1:chrome(c,b,smooth(b,55.61,56.51))
 if b>=55.74:return
 focus=out(b,38.85,40.57)
 dx=-940*(1-focus)-940*take-22*resolve
 scale=1.+.017*(b-40)-.012*max(0.,b-45)
 fix=extend-resolve
 left=mix(442,457,focus)+dx
 good=b>47.5
 k=out(b,41.19,42.06)
 zoom=1.+.017*(b-47)+.023*press
 # Carry the actual mark, test area and heading, on separate depth planes.
 mx=mix(left-244*scale,960-611*zoom,fix)
 my=mix(526-184*scale,540-264*zoom,fix)
 mark(c,mx,my,mix(105*scale,119*zoom,fix))
 if fix<.42:
    xf(c,left,526,scale)
    c.save()
    c.translate((mx-left)/scale+244,(my-526)/scale+184)
    c.clipRect(rect(-178,-255,220*(1-smooth(fix,0.,.31)),133))
    txt(c,'Codex',-176,-185,48,INK,'Semibold',-.027,0)
    c.restore()
    c.save()
    c.clipRect(rect(-390,-122,793,143))
    c.translate(0,-195*smooth(fix,.04,.39))
    if not good:
        rise(c,'Checking city lights',-278,-60,64,b,39.05,1.,INK,'Medium',-.041,.11,200,0)
    else:
        rise(c,'Testing again',-278,-64,82,b,49.57,.82,INK,'Medium',-.046,.12,51.58,0)
        rise(c,'Tests passed',-278,-64,83,b,52.02,.87,INK,'Medium',-.046,.12,200,0)
    c.restore()
    c.restore()
 if fix>.36:
    c.save();c.clipRect(rect(mx+61,my-86,948,155))
    txt(c,'Fixing the light mask',mx+76*zoom,my-3+160*(1-smooth(fix,.36,.95)),69*zoom,INK,'Medium',-.035,0)
    c.restore()
 # The failed row becomes the body of the patch. The green line unfolds below it.
 q=out(b,40.15,41.17)
 if q<.001:return
 open2=e(b,45.68,46.94,1.9)
 z=mix(scale,zoom,fix)
 cy=mix(526+93*scale+30*(1-q),540+61*zoom,fix)
 cx=mix(left+7*scale,960,fix)
 half=mix(293,677,fix)
 rowH=mix(115,140,fix)
 roll=smooth(fix,.047,.571)
 hd=114*roll
 foot=139*open2*roll
 if good:foot+=104*(1-roll)
 y=-rowH/2
 xf(c,cx,cy,z)
 layer(c,q)
 # Preserve one continuous clipping contour all the way through.
 total=hd+rowH+foot
 contour=31+fix*7
 if roll>.01:
    soft(c,-half,y-hd,half*2,total,contour,.68*roll)
 rr(c,-half,y-hd,half*2,total,contour,W)
 c.save();clipbox(c,-half,y-hd,half*2,total,contour)
 if not good:
    rr(c,-half,y,half*2,rowH,0,tint(tint(0xf4f5f7,0xffeeee,k),0xffe6e5,fix))
 else:
    rr(c,-half,y,half*2,rowH,0,0xffe6e5,smooth(fix,.3,.76))
    rr(c,-half,y+rowH-1,half*2,foot+1,0,0xdaf6df,smooth(fix,.22,.71))
 if fix<.51:
    leave=smooth(fix,.14,.49)
    c.save();c.clipRect(rect(-half,y,2*half,total-hd));c.translate(0,-(168+108*good)*leave)
    if not good:
        spinner(c,b,-227,0,22,BLUE,1-k)
        completed(c,-227,0,rubber(b,41.17,42.19),RED,24,True)
        txt(c,'Daylight test',-177,0,40,INK,'Medium',-.021,0)
        txt(c,'Failed' if b>=41.28 else 'Running',243,0,38,RED if b>=41.28 else GREY,'Regular',-.013,1)
    else:
        for j,s in enumerate(['Lights off by day','Lights on at night']):
            yi=-4+104*j
            if j:line(c,-275,yi-52,258,yi-52,1.3,0xe6e7ea)
            a=rubber(b,50.71+j*.92,51.81+j*.92)
            txt(c,s,-198,yi,46,INK,'Regular',-.021,0)
            spinner(c,b,-250,yi,23,BLUE,1-clip(a))
            completed(c,-250,yi,a,GREEN)
    c.restore()
 if fix>.23:
    c.save();c.clipRect(rect(-half,y-hd,half*2,hd))
    rr(c,-half,y-hd,2*half,hd,0,0xf6f7f9)
    icon(c,'terminal',-half+76,y-57,46,INK)
    txt(c,'earth.frag',-half+126,y-56,43,INK,'Medium',-.021,0)
    txt(c,'+1',half-200,y-56,37,GREEN,'Mono')
    txt(c,'−1',half-114,y-56,37,RED,'Mono')
    c.restore()
    for j in range(2):
        a=smooth(fix,.19,.8) if not j else smooth(fix,.19,.8)*out(b,46.02,47.26)
        y1=139*j
        if not good and j:
            rr(c,-half,y1-70,half*2,140,0,0xdaf6df)
        c.save();clipbox(c,-half,y1-70,2*half*a,141)
        c.translate(0,115*(1-smooth(fix,.19,.52)))
        txt(c,'24',-half+80,y1,42,0x737681,'Mono')
        txt(c,['−','+'][j],-half+182,y1,55,[RED,GREEN][j],'Mono')
        segments=[('lights',0x163b76),(' *= ',0x9341b1)]
        if j:segments.extend([('1.0',0x0c5cc0),(' - ',0x9341b1)])
        segments.append(('daylight;',INK))
        pos=-half+263
        for word,col in segments:
            w1=width(word,69,'Mono')
            if word in ['1.0',' - ']:rr(c,pos,y1-52,w1+1,104,4,0x73dd90,.54+.4*press)
            txt(c,word,pos,y1,69,col,'Mono',0,0)
            pos+=w1
        c.restore()
 c.restore()
 rr(c,-half,y-hd,2*half,total,contour,0xdedfe3,roll,stroke=2)
 c.restore()
 c.restore()
 if not good and fix<.34:
    xf(c,left,526,scale)
    rise(c,'Lights are on in daylight.',-278,220,43,b,41.27,.65,0x35373c,'Regular',-.019,.05,43.32,0)
    c.restore()
def chrome(c,b,o):
 if o<=0:return
 icon(c,'earth',119,99,51,W,o,1.35)
 txt(c,'Atlas',161,97,48,W,'Medium',-.033,0,o)
 icon(c,'rotate',1795,99,49,W,o,1.55)
def scrub(c,b,x,y,w,k,o=1,cursor=0):
 if o<=0:return
 xf(c,x,y,w/708)
 icon(c,'sun',-353,0,50,W,o,1.7)
 icon(c,'moon',353,0,47,W,o,1.72)
 rr(c,-284,-4,568,8,4,W,.32*o)
 rr(c,-284,-4,568*k,8,4,W,o)
 sx=mix(-284,284,k)
 disk(c,sx,0,29,W,o*.13)
 disk(c,sx,0,17+3*cursor,W,o)
 c.restore()


