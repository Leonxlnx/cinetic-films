"""Static shutter comparisons for the moment the label crosses the large at-sign.

Investigate the difference between exposing foreground and mask independently and
integrating their joint opacity. The latter is relevant only where both move rapidly
past one another in opposite directions, and only for the short crossing.
"""
from mention_tests import *

def unit_roi(x,y,w,h):
    surface,data=store_alpha(w,h)
    c=surface.getCanvas()
    c.translate(-x,-y)
    return c,surface,data

def unit_draw(unit,run,pose=None):
    canvas,surface,data=unit
    canvas.clear(0)
    canvas.save()
    if pose is not None:
        canvas.translate(pose.x,pose.y)
        canvas.scale(pose.k,pose.k)
    canvas.drawPath(run.path,sk.Paint(AntiAlias=True,Color=0xffffffff))
    canvas.restore()
    surface.flushAndSubmit()
    return data.astype('float32')*(1./255.)

def stencil(t,w=400,h=126):
    x,y=joined_label(t).map(*LABEL_RUN.anchor())
    unit=unit_roi(round(x)-w//2,round(y)-h//2,w,h)
    a=joined_label(t-.5)
    b=joined_label(t+.5)
    speed=points_dist(a.box(LABEL_RUN.ink),b.box(LABEL_RUN.ink))
    exposure=min(.24,4.6/max(.0001,speed))
    n=48
    paper=[]
    original=[]
    short=[]
    still=[]
    for i in range(n):
        tau=(i+.5)/n-.5
        paper.append(unit_draw(unit,joined_window(t+tau*.29)))
        original.append(unit_draw(unit,LABEL_RUN,joined_label(t+tau*.24)))
        short.append(unit_draw(unit,LABEL_RUN,joined_label(t+tau*exposure)))
        still.append(unit_draw(unit,LABEL_RUN,joined_label(t+tau*.062)))
    a,b,c,d=(np.asarray(q) for q in (paper,original,short,still))
    return a,b,c,d

def simplified(m,g,joined=False):
    # Use the green channel as a luminance proxy for near-neutral artwork.
    white=255.
    light=246.
    dark=28.
    blank=m.mean(axis=0)*light
    contact=(m*g).mean(axis=0) if joined else m.mean(axis=0)*g.mean(axis=0)
    alpha=g.mean(axis=0)
    ink=blank+alpha*white+contact*(dark-light-white)
    image=np.clip(np.rint(ink),0.,255.).astype('uint8')
    return image

def inspect(stamps=(467.,471.,473.)):
    width=416
    height=112
    cols=len(stamps)
    board=Page((width+7)*cols,(height+7)*4,back=0x323234)
    for i,t in enumerate(stamps):
        m,a,b,c=stencil(t,width,height)
        still=unit_draw(unit_roi(round(joined_label(t).map(*LABEL_RUN.anchor())[0])-width//2,
                                 540-height//2,width,height),LABEL_RUN,joined_label(t))
        core=still>.8
        mask=m.mean(axis=0)
        base=mask*246.
        near=(mask>.10)&(mask<.90)&core
        variants=(simplified(m,a),simplified(m,b),simplified(m,b,True),simplified(m,c,True))
        print('Time',int(t),'ink',int(core.sum()),'in transition',int(near.sum()))
        for j,r in enumerate(variants):
            contrast=np.abs(r-base)
            var=(r.astype('float32')-variants[1])
            print(j,'avg ink contrast',round(float(contrast[core].mean()),2),
                'poor contrast pixels',int((core&(contrast<55.)).sum()),
                'avg edge',round(float(contrast[near].mean()),1),
                'diff peak',round(float(np.max(np.abs(var))),1))
            rgba=cv2.cvtColor(r,cv2.COLOR_GRAY2RGBA)
            board.paste(rgba,(width+7)*i,(height+7)*j)
    keep('proof/mention-shutter-study.png',board)
if __name__=='__main__':
    guard.budget(P,10)
    inspect()
