"""A second ask. The words land directly in the user message at the same size."""
from live import *
REQ=PHONE_C
FIRST_KEYS=[1457+k for k in (0,2,4,6,8,10,11,14,16,18,20,22)]
RETURN_F=1543.
FINAL_C=1.231

def request_cameras(q):
    text_w=q.press.measure(REQ,17.35,'text',-.009)[0]
    clip=fit(COM[0]+24.+text_w*.5,766.,5.08,960.,522.)
    left,bubble_w=bubble_size(q,REQ)
    record=fit(left+bubble_w*.5,171.+23.2,5.08*17.35/16.,960.,522.)
    return clip,record
def caret_indicator(g,x,y,h,a=1.):
    s=h*.051
    d=h*.22
    g.tile(x-1.6*s,y-h*.51,s*3.2,h*1.02,s*1.5,SURFACE,a*.75)
    for k in (-1.,1.):
        g.tile(x-d*.5-s,y+k*h*.47-s*1.41,d+s*2.,s*2.82,s*1.15,SURFACE,a*.78)
    g.tile(x-.59*s,y-h*.47,1.18*s,h*.94,.31*s,0x151515,a)
    for k in (-1.,1.):
        g.tile(x-d*.5,y+k*h*.47-s*.52,d,s*1.04,s*.37,0x151515,a)
def request(scene,f,variant=0):
    if f<1385.:return hover(scene,f,variant)
    q=scene.ui
    target,bubble=request_cameras(q)
    if f<RETURN_F:
        initial=view_at(f,variant)
        glide=coast(f,1385.,1418.)
        close=ease(f,1414.,1459.,2.46)
        cam=lenslock(initial,target,close,172.,766.,53.,38.)
        edit=typing(REQ,FIRST_KEYS,f)
        focus=glide_caret(f,1419.,1543.)*(1.-.91*active(f,1503.,1516.,4.,5.))
        if f<1420.:focus=.0
        data=Session(cam=cam,chat=3 if f<1420. else 4,draft=edit,
                     sky=.723,phase=.23,focus=focus,labelAlpha=1.-smooth(f,1439.,1454.),send=punch(f,1543.,4.,8.),collapse=FINAL_C*coast(f,1419.,1454.))
        desktop(scene,data)
        hush=coast(f,1430.,1457.)
        if hush>.0:scene.near((960.,516.,1544.,534.),hush,77.,221.,rad=18.,fog=.26,wash=.0)
        u,v=sweep(f)
        mx,my=site_cursor(cam,(u,v))
        tx,ty=point(cam,156.,766.)
        x,y=arc((mx,my),(tx,ty),glide,61.,103.)
        hand=smooth(f,1411.,1415.)
        shrink=smooth(f,1422.,1436.)
        shot=punch(f,1420.,5.,8.)
        if f<1436.:
            q.pointer(x,y,76.,False,shot,1.-hand)
            caret_indicator(q,x,y,58.-shot*6.,hand*(1.-shrink))
            scene.flush()
        return
    move=ease(f,1549.,1596.,2.18)
    cam=lenslock(bubble,FULL,move,737.,194.,127.,-42.)
    state=5 if f<1603. else 6
    show=smooth(f,1602.,1611.)
    changes=smooth(f,1609.,1618.)
    hit=1.-snap(f,1543.,1558.)
    recover=punch(f,1549.5,4.,7.)
    pressure=(hit*8.6-recover*1.12,hit*5.1-recover*1.27)
    session=Session(cam=cam,chat=state,sky=.723,phase=.23,answer=show,changes=changes,
                    messagePressure=pressure)
    desktop(scene,session)
    if f<1573.:
        hush=1.-coast(f,1552.,1573.)
        scene.near((960.,522.,1086.,331.),hush,92.,314.,rad=31.,fog=.48,wash=.0)
def story(scene,f):request(scene,f,scene.unit)
if __name__=='__main__':
    posebook(story,'tap',[
       [1059,1071,1099,1147,1164,1183,1197,1227,1258],
       [1294,1341,1366,1385,1401,1419,1431,1440,1458],
       [1469,1507,1542,1543,1558,1575,1593,1617,1622]])
